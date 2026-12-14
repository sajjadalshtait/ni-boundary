"""Check published noninferiority claims against reported interval bounds."""
import argparse
import csv
import json
import hashlib
import io
import re
from collections import Counter

VERSION = "0.4.0"
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = "id scale better lower upper boundary claim".split()


def number(value):
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)(?:[eE][+-]?[0-9]+)?", value.strip()):
        raise ValueError("Expected a decimal number")
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Expected a decimal number") from None
    if not result.is_finite():
        raise ValueError("Non-finite number")
    return result


def audit(row):
    if set(row) != set(FIELDS) or any(not v or not v.strip() for v in row.values()):
        raise ValueError("Missing or extra fields")
    for key, options in (("scale", ("difference", "ratio")),
                         ("better", ("higher", "lower")),
                         ("claim", ("met", "not_met", "unknown"))):
        if row[key] not in options:
            raise ValueError(f"{key} must be one of {options}")
    lo, hi, boundary = (number(row[k]) for k in ("lower", "upper", "boundary"))
    if lo > hi:
        raise ValueError("Reversed interval")
    ratio = row["scale"] == "ratio"
    if ratio and min(lo, boundary) <= 0:
        raise ValueError("Ratios must be positive")
    higher = row["better"] == "higher"
    null = 1 if ratio else 0
    if (boundary >= null if higher else boundary <= null):
        raise ValueError("Boundary must lie on the harmful side of the null")
    key = "lower" if higher else "upper"
    edge = lo if higher else hi
    passed = edge > boundary if higher else edge < boundary
    result = "met" if passed else "not_met"
    if edge == boundary:
        result, flag = "touches_boundary", "review_precision"
    elif row["claim"] == "unknown":
        flag = "no_claim"
    else:
        flag = "consistent" if row["claim"] == result else "review_claim"
    return dict(bound=key, value=row[key], criterion=result, flag=flag)


def batch(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("Expected header: " + ",".join(FIELDS))
    records = [(reader.line_num, row) for row in reader]
    ids = Counter((row.get("id") or "").strip() for _, row in records)
    for line, row in records:
        item = dict(line=line, inputs={k: row[k] for k in FIELDS})
        try:
            result = audit(row)
            if ids[row["id"].strip()] > 1:
                raise ValueError("Duplicate id")
            item.update(result)
        except ValueError as exc:
            item.update(flag="invalid", error=str(exc))
        yield item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--format", choices=["json", "html", "csv"], default="json")
    args = parser.parse_args()
    try:
        raw = args.csv.read_bytes()
        rows = list(batch(io.StringIO(raw.decode("utf-8-sig"), newline="")))
        if not rows:
            raise ValueError("No observations")
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    if args.format == "html":
        from review_report import render
        print(render(rows, hashlib.sha256(raw).hexdigest(), VERSION))
    elif args.format == "csv":
        import sys
        writer = csv.writer(sys.stdout, lineterminator="\n")
        keys = ["bound", "value", "criterion", "flag", "error"]
        writer.writerow(["line", "id", *keys])
        for row in rows:
            label = row["inputs"]["id"] or ""
            if label.lstrip().startswith(("=", "+", "-", "@")):
                label = "'" + label
            writer.writerow([row["line"], label, *(row.get(k, "") for k in keys)])
    else:
        print(json.dumps(rows, indent=2))
    return int(any(r["flag"] != "consistent" for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
