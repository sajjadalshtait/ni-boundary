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
                         ["invalid", "consistent", "invalid"])

    def test_header(self):
        with self.assertRaises(ValueError):
            list(batch(io.StringIO("wrong\n")))
