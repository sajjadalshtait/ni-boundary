import io
import unittest
from ni_audit import audit, batch, FIELDS


def case(**changes):
    return dict(dict(zip(FIELDS, "a difference higher -2 3 -5 met".split())), **changes)


class AuditTests(unittest.TestCase):
    def test_bounds(self):
        for scale, better, lo, hi, margin, expected in [
            ("difference","higher","-2","3","-5","met"),
            ("difference","lower","-2","3","2","not_met"),
            ("ratio","higher","0.7","1.3","0.8","not_met"),
            ("ratio","lower","0.7","1.3","1.4","met"),
        ]:
            with self.subTest(scale=scale, better=better):
                r = audit(case(scale=scale, better=better, lower=lo, upper=hi,
                               boundary=margin, claim=expected))
                self.assertEqual(r["flag"], "consistent")

    def test_precision(self):
        self.assertEqual(audit(case(boundary="-2.00"))["flag"], "review_precision")
        self.assertEqual(audit(case(boundary="-2.00000000000000001"))["criterion"], "met")

    def test_disagreement(self):
        self.assertEqual(audit(case(claim="not_met"))["flag"], "review_claim")

    def test_unknown(self):
        self.assertEqual(audit(case(claim="unknown"))["flag"], "no_claim")

    def test_invalid(self):
        for change in [dict(lower="NaN"), dict(upper="Infinity"), dict(upper="-4"),
                       dict(boundary="0"), dict(scale="ratio", boundary=".8"),
                       dict(claim="yes"), dict(better="up"), dict(scale="log"),
                       dict(id=" "), dict(lower="bad")]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                audit(case(**change))

    def test_batch(self):
        line = ",".join(case().values()) + "\n"
        data = ",".join(FIELDS) + "\nshort\n" + line * 2
        self.assertEqual([r["flag"] for r in batch(io.StringIO(data))],
                         ["invalid", "invalid", "invalid"])

    def test_header(self):
        with self.assertRaises(ValueError):
            list(batch(io.StringIO("wrong\n")))


class EndToEnd(unittest.TestCase):
    def cli(self, filename, fmt="json"):
        import subprocess
        import sys
        return subprocess.run([sys.executable, "ni_audit.py", filename, "--format", fmt],
                              capture_output=True, text=True, check=False)

    def test_published(self):
        import json
        result = self.cli("published.csv")
        self.assertEqual(result.returncode, 0)
        self.assertEqual([r["criterion"] for r in json.loads(result.stdout)], ["met", "not_met"])

    def test_legacy(self):
        import json
        from pathlib import Path
        result = self.cli("example.csv")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), json.loads(Path("example.json").read_text()))

    def test_missing(self):
        self.assertEqual(self.cli("absent.csv").returncode, 2)

    def test_html(self):
        import hashlib
        from pathlib import Path
        text = self.cli("example.csv", "html").stdout
        self.assertIn(hashlib.sha256(Path("example.csv").read_bytes()).hexdigest(), text)
        self.assertEqual(text.count("<tr data-flag="), 4)

    def test_escaping(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.csv"
            path.write_text(",".join(FIELDS) + "\n=1+1,difference,lower,0,1,2,met\n"
                            "<img src=x>,ratio,higher,1,2,.9,unknown\n", encoding="utf-8-sig")
            self.assertNotIn("<img", self.cli(path, "html").stdout)
            self.assertIn("'=1+1", self.cli(path, "csv").stdout)

    def test_reject_underscores(self):
        with self.assertRaises(ValueError):
            audit(case(upper="1_0"))

    def test_direction_symmetry(self):
        for start in range(-10, 11):
            for width in range(1, 7):
                end = start + width
                for margin in range(1, 6):
                    a = audit(case(lower=str(start), upper=str(end), boundary=str(-margin)))
                    b = audit(case(lower=str(-end), upper=str(-start), boundary=str(margin),
                                   better="lower"))
                    self.assertEqual(a["criterion"], b["criterion"])

    def test_reciprocal_symmetry(self):
        from decimal import Decimal
        for lo, hi in [(".5","2"),(".8","1"),("1","4")]:
            a = audit(case(scale="ratio", lower=lo, upper=hi, boundary=".8"))
            b = audit(case(scale="ratio", lower=str(1/Decimal(hi)), upper=str(1/Decimal(lo)),
                           boundary="1.25", better="lower"))
            self.assertEqual(a["criterion"], b["criterion"])
