"""Check numeric presence in user-supplied PubMed XML exports, without network access."""
import argparse
import csv
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def normalize(a):
    return a.translate(str.maketrans('−–·  ', '--.  '))


def verify(paths):
    abstracts = {}
    for path in paths:
        for item in ET.parse(path).findall('PubmedArticle'):
            uid = 'PMID' + item.findtext('MedlineCitation/PMID')
            abstracts[uid] = normalize(' '.join(''.join(x.itertext()) for x in
                                                item.findall('.//Article/Abstract/AbstractText')))
    count = 0
    errors = []
    for source in ('benchmark.csv', 'context.csv'):
        with (ROOT / source).open(encoding='utf8') as f:
            for row in csv.DictReader(f):
                uid = row['id']
                a = abstracts.get(uid, '')
                pair = re.escape(row['lower']) + r'.{0,12}' + re.escape(row['upper'])
                m = re.escape(row['boundary'].lstrip('-'))
                if not re.search(pair, a) or not re.search('margin.{0,65}' + m, a, re.I):
                    errors.append(uid)
                count += 1
    return count, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xml', nargs='+', type=Path)
    count, errors = verify(parser.parse_args().xml)
    print('Numeric text matches:', count-len(errors), '/', count)
    if errors:
        raise SystemExit('Inspect: ' + ', '.join(errors))
