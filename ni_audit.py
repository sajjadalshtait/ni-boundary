"""Check published noninferiority claims against reported interval bounds."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = "id scale better lower upper boundary claim".split()


def number(value):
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
    seen = set()
    for row in reader:
        item = dict(line=reader.line_num, inputs={k: row[k] for k in FIELDS})
        try:
            result = audit(row)
            label = row["id"].strip()
            if label in seen:
                raise ValueError("Duplicate id")
            seen.add(label)
            item.update(result)
        except ValueError as exc:
            item.update(flag="invalid", error=str(exc))
        yield item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as source:
            rows = list(batch(source))
        if not rows:
            raise ValueError("No observations")
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(rows, indent=2))
    return int(any(r["flag"] != "consistent" for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
