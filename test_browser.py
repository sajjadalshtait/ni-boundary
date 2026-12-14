"""Optional offline browser checks. Requires playwright and Chromium."""
import json
import os
import unittest
from pathlib import Path
from ni_audit import batch

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

ROOT = Path(__file__).resolve().parent


@unittest.skipUnless(sync_playwright and os.getenv('NI_CHROMIUM'), 'set NI_CHROMIUM to a Chromium executable')
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=os.environ['NI_CHROMIUM'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.page = self.browser.new_page(viewport={'width': 1300, 'height': 900}, offline=True)
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(4500)
        self.page.goto((ROOT / 'index.html').as_uri())

    def test_import_export(self):
        expected = []
        for filename in ('benchmark.csv', 'context.csv', 'example.csv', 'published.csv'):
            path = ROOT / filename
            with path.open() as f:
                expected.extend(batch(f))
            self.page.set_input_files('#file', path)
            self.page.wait_for_function("n=>document.querySelectorAll('tbody tr').length===n", arg=len(expected))
        with self.page.expect_download() as download:
            self.page.click('#export')
        actual = json.loads(download.value.path().read_text())
        self.assertEqual(len(expected), len(actual))
        for a, b in zip(actual, expected):
            del b['line']
            self.assertEqual(a, b)
        self.page.select_option('#filter', 'review')
        self.assertEqual(self.page.locator('tbody tr').count(), 5)
        self.page.fill('#search', '40412428')
        self.assertEqual(self.page.locator('tbody tr').count(), 1)

    def test_viewports(self):
        for w in (390, 1300):
            self.page.set_viewport_size({'width': w, 'height': 844})
            self.assertLessEqual(self.page.evaluate('document.body.scrollWidth'), w)
            self.assertTrue(self.page.locator('#plot rect').is_visible())
            self.assertEqual(self.page.inner_text('#result'), 'Criterion met')

    def test_precision_and_direction(self):
        self.page.fill('#upper', '1.00000000000000000001')
        self.assertEqual(self.page.inner_text('#result'), 'Criterion not met')
        self.page.fill('#upper', '1.00')
        self.assertEqual(self.page.inner_text('#result'), 'At the boundary')
        self.page.select_option('#better', 'higher')
        self.page.fill('#boundary', '-.2')
        self.assertEqual(self.page.inner_text('#result'), 'At the boundary')
        self.page.select_option('#scale', 'ratio')
        self.assertEqual(self.page.inner_text('#result'), 'Check inputs')

    def test_duplicates_and_malformed(self):
        for _ in range(2):
            self.page.click('button.main')
        self.assertEqual(self.page.get_by_text('Duplicate id').count(), 2)
        self.page.set_input_files('#file', {'name':'bad.csv', 'mimeType':'text/csv', 'buffer':b'id,bad\n1,2'})
        self.page.wait_for_selector('#error:not(:empty)')
        self.assertEqual(self.page.locator('tbody tr').count(), 2)

    def test_excel_roundtrip(self):
        self.page.click('#try')
        with self.page.expect_download() as d:
            self.page.click('#blank')
        path = d.value.path()
        self.page.set_input_files('#file', {'name':'t.xlsx','mimeType':'application/octet-stream','buffer':path.read_bytes()})
        self.page.wait_for_function("document.querySelectorAll('tbody tr').length===5")
        with self.page.expect_download() as d:
            self.page.click('#xlsx')
        self.assertEqual(d.value.path().read_bytes()[:2], b'PK')

    def test_equivalence(self):
        self.page.locator('#equiv summary').click()
        self.assertIn('strictly inside', self.page.inner_text('#eqOut'))
        self.page.fill('#eqH', '0.7')
        self.assertIn('unrounded', self.page.inner_text('#eqOut'))
        self.page.fill('#eqH', '0.6')
        self.assertIn('not contained', self.page.inner_text('#eqOut'))
        self.assertIn('touches_boundary', self.page.inner_text('#sensitivity'))

    def test_planning(self):
        self.page.locator('#power summary').click()
        self.assertIn('per arm: 63 ', self.page.inner_text('#plan'))
        self.page.fill('#sd', '-2')
        self.assertIn('Check values', self.page.inner_text('#plan'))

    def test_chart(self):
        self.page.click('#try')
        self.page.locator('#forest summary').click()
        self.assertIn('Filter', self.page.inner_text('#chart'))
        self.page.fill('#search', 'pain_')
        self.assertEqual(self.page.locator('#chart circle').count(), 2)

    def test_planning_against_scipy(self):
        from itertools import product
        import math
        try:
            from scipy.stats import norm
        except ImportError:
            self.skipTest("Optional reference check requires SciPy")
        cases = list(product([1, 10, 23], [2, 4, 10], [-1, 0, .8],
                             ["0.025", "0.05", "0.01"], ["0.80", "0.90", "0.95"], [5, 50, 170]))
        results = self.page.evaluate("cases=>cases.map(args=>plan(...args))", cases)
        for (sd, margin, effect, alpha, target, n), result in zip(cases, results):
            z = norm.isf(float(alpha))
            gap = (margin + effect) / sd
            expected = max(2, math.ceil(2 * ((z + norm.ppf(float(target))) / gap) ** 2))
            self.assertEqual(expected, result["size"])
            self.assertLess(abs(result["power"] - norm.cdf(math.sqrt(n/2)*gap-z)), 1e-7)
