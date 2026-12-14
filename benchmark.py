"""Reproduce the descriptive check. No network or third-party packages."""
import csv
from collections import Counter
from pathlib import Path
from fractions import Fraction

from ni_audit import batch

ROOT = Path(__file__).resolve().parent


def run():
    with (ROOT / 'sources.csv').open(encoding='utf8') as file:
        sources = list(csv.DictReader(file))
    by_id = {s['id']: s for s in sources}
    seen = set()
    counts = Counter()
    for sample in ('benchmark', 'context'):
        with (ROOT / (sample + '.csv')).open(encoding='utf8') as file:
            rows = list(batch(file))
        for result in rows:
            row = result['inputs']
            uid = row['id']
            src = by_id[uid]
            if uid in seen or src['sample'] != sample or src['url'] != 'https://pubmed.ncbi.nlm.nih.gov/' + uid[4:] + '/':
                raise ValueError(uid)
            seen.add(uid)
            # Independent arithmetic expression: positive signed clearance.
            left, right, threshold = map(Fraction, (row['lower'], row['upper'], row['boundary']))
            distance = left - threshold if row['better'] == 'higher' else threshold - right
            expected = 'touches_boundary' if not distance else ('met' if distance > 0 else 'not_met')
            if result.get('criterion') != expected:
                raise ValueError('Arithmetic disagreement: ' + uid)
            counts[sample, row['claim'], result['flag']] += 1
    if len(seen) != len(sources):
        raise ValueError('Duplicate or missing evidence record')
    return counts


if __name__ == '__main__':
    for key, count in sorted(run().items()):
        print(*key, count)
