"""Local, self-contained HTML output for NI Boundary."""
from collections import Counter
from html import escape
from string import Template

PAGE = Template("""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>NI Boundary | Review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f7fa;color:#142e40;font:16px/1.5 system-ui}
main{max-width:1200px;margin:auto;padding:4vw}header{background:#102f43;color:white;border-radius:18px;padding:26px}
h1{font-size:clamp(24px,4vw,40px);margin:8px 0}small{color:#586b78}header small{color:#a6e6dd;letter-spacing:2px}
section,nav{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0;align-items:center}
article{background:white;padding:16px;border:1px solid #d9e3ea;border-radius:12px;flex:1;min-width:125px}
b{display:block;font-size:26px}input,select{font:inherit;padding:8px;border:1px solid #9cabba;border-radius:8px;max-width:100%}
div{overflow:auto;border-radius:12px}table{border-collapse:collapse;width:100%;background:white;font-size:14px}
td,th{padding:14px 12px;text-align:left;border-bottom:1px solid #e3e8ec;max-width:290px;overflow-wrap:anywhere}
th{background:#deebf0}td:last-child{color:#973710;font-weight:bold}tr[data-flag=consistent] td:last-child{color:#006356}
footer{margin-top:22px;overflow-wrap:anywhere}code{font-size:13px}
@media print{nav{display:none}div{overflow:visible}td,th{padding:4px;font-size:10px}}
</style><main><header><small>NI BOUNDARY &nbsp; / &nbsp; $version</small>
<h1>Noninferiority review</h1>Check the reported interval against the stated boundary. Review flagged rows in the source.</header>
<section>$cards</section>
<nav><input type="search" aria-label="Search rows" placeholder="Search rows" id="query">
<select id="filter" aria-label="Filter by flag"><option value="">All flags</option>$options</select>
<output id="count" aria-live="polite">$total rows</output></nav>
<div><table><thead><tr><th>ID / line</th><th>Measure</th><th>Interval</th><th>Required rule</th><th>Claim</th><th>Result</th><th>Flag</th></tr></thead>
<tbody>$body</tbody></table></div>
<footer>Equality requires a precision check. A failed criterion does not establish inferiority.
Invalid rows are excluded from interpretation. Check confidence level, units and direction manually.
<p><small>Input SHA-256 &nbsp; <code>$digest</code></small></p></footer></main>
<script>
const q=document.querySelector('#query'),f=document.querySelector('#filter');
function update(){
 let n=0;
 for(const row of document.querySelectorAll('tbody tr')){
 row.hidden=(f.value!=='' && row.dataset.flag!==f.value) ||
 !row.textContent.toLowerCase().includes(q.value.trim().toLowerCase());
 if(!row.hidden)n++;
 }
 document.querySelector('#count').textContent=n+' rows';
}
q.oninput=f.onchange=update;
</script></html>""")


def render(rows, digest, version):
    counts = Counter(r['flag'] for r in rows)
    summary = {'Total': len(rows), 'Consistent': counts['consistent'],
               'Check claim': counts['review_claim'], 'Precision': counts['review_precision'],
               'No claim': counts['no_claim'], 'Invalid': counts['invalid']}
    cards = ''.join(f'<article>{k}<b>{v}</b></article>' for k, v in summary.items())
    options = ''.join(f'<option>{flag}</option>' for flag in sorted(counts))
    body = []
    for row in rows:
        data = row['inputs']
        rule = '—'
        if 'bound' in row:
            op = '>' if row['bound'] == 'lower' else '<'
            rule = f"{row['bound']} {row['value']} {op} {data['boundary']}"
        parts = [f"{data['id']} / {row['line']}", f"{data['scale']} · {data['better']} better",
                 f"[{data['lower']}, {data['upper']}]", rule, data['claim'],
                 row.get('criterion', row.get('error')), row['flag']]
        cells = ''.join(f'<td>{escape(str(x))}</td>' for x in parts)
        body.append(f"""<tr data-flag="{row['flag']}">{cells}</tr>""")
    return PAGE.substitute(cards=cards, options=options, body=''.join(body),
                           total=len(rows), digest=digest, version=version)
