import markdown, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'opportunity-factory'
src = (ROOT / 'OPPORTUNITY_FACTORY_Concept_v2.md').read_text(encoding='utf-8')
# Drop the leading title block — the HTML cover already shows it
src = re.sub(r'\A\s*#\s*OPPORTUNITY FACTORY\s*\n+##\s*[^\n]*\n', '', src, count=1)

html_body = markdown.markdown(src, extensions=['tables', 'sane_lists', 'attr_list', 'fenced_code'])

# Wrap <table> in scroll container
html_body = html_body.replace('<!-- diagram-note -->', '')

html_body = html_body.replace('<table>', '<div class="tbl"><table>').replace('</table>', '</table></div>')

CSS = """
:root{
  --ink:#12181f; --ink2:#3b4654; --muted:#6b7787; --line:#e2e7ee;
  --bg:#ffffff; --panel:#f7f9fc; --accent:#0b5cad; --accent2:#0a7d6b;
  --warn:#b45309; --warnbg:#fff8ec; --notebg:#eef4fb;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:"Segoe UI","Noto Naskh Arabic","Tahoma",system-ui,-apple-system,sans-serif;
  font-size:16.5px; line-height:1.95; direction:rtl; text-align:right;
}
.page{max-width:1000px;margin:0 auto;padding:0 28px 100px}

/* Cover */
.cover{
  background:linear-gradient(135deg,#0c2340 0%,#123a63 45%,#0a5c6b 100%);
  color:#fff; margin:0 -28px 56px; padding:64px 52px 56px;
  border-bottom:5px solid #0a9d8a;
}
.cover .kicker{font-size:13px;letter-spacing:.22em;text-transform:uppercase;opacity:.72;margin:0 0 18px;font-weight:600}
.cover h1{font-size:44px;line-height:1.15;margin:0 0 12px;font-weight:800;letter-spacing:-.5px}
.cover h2{font-size:21px;font-weight:400;margin:0 0 30px;opacity:.93;line-height:1.6}
.cover .meta{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.cover .meta span{
  background:rgba(255,255,255,.11); border:1px solid rgba(255,255,255,.2);
  padding:7px 14px;border-radius:8px;font-size:13px;line-height:1.5;
}
.cover .tagline{
  margin-top:30px;padding:18px 22px;border-right:4px solid #35d3bd;
  background:rgba(0,0,0,.18);border-radius:0 8px 8px 0;font-size:16px;line-height:1.85;
}

/* Headings */
h1{font-size:33px;margin:78px 0 22px;padding-bottom:16px;border-bottom:3px solid var(--ink);font-weight:800;letter-spacing:-.4px}
h1:first-of-type{margin-top:20px}
h2{font-size:25px;margin:56px 0 18px;font-weight:750;color:var(--accent);letter-spacing:-.2px}
h2::before{content:"";display:inline-block;width:5px;height:22px;background:var(--accent2);margin-left:12px;vertical-align:-3px;border-radius:2px}
h3{font-size:19.5px;margin:36px 0 14px;font-weight:700;color:var(--ink)}
h4{font-size:16.5px;margin:24px 0 10px;font-weight:700;color:var(--ink2)}
p{margin:0 0 14px}
strong{font-weight:700;color:#0a1a2b}

/* Lists */
ul,ol{margin:0 0 16px;padding-right:24px}
li{margin-bottom:8px}
li::marker{color:var(--accent2);font-weight:700}

/* Tables */
.tbl{overflow-x:auto;margin:22px 0 30px;border:1px solid var(--line);border-radius:10px;box-shadow:0 1px 3px rgba(16,32,56,.05)}
table{border-collapse:collapse;width:100%;font-size:14.6px;background:#fff}
thead th{
  background:#0c2340;color:#fff;padding:13px 14px;text-align:right;
  font-weight:650;font-size:13.6px;line-height:1.6;border-left:1px solid rgba(255,255,255,.14);
  position:sticky;top:0;
}
thead th:last-child{border-left:none}
tbody td{padding:12px 14px;border-bottom:1px solid var(--line);border-left:1px solid #eef2f7;vertical-align:top;line-height:1.75}
tbody td:last-child{border-left:none}
tbody tr:nth-child(even){background:#fafbfd}
tbody tr:hover{background:#f2f7fd}
tbody tr:last-child td{border-bottom:none}

/* Code / flow diagrams */
code{background:#eef2f7;padding:2px 5px;border-radius:4px;font-family:"Cascadia Mono","Consolas",monospace;font-size:.875em;direction:ltr;display:inline-block}
pre{
  background:#0c1a2b;color:#d7e3f0;padding:22px 24px;border-radius:10px;overflow-x:auto;
  direction:ltr;text-align:left;font-family:"Cascadia Mono","Consolas",monospace;
  font-size:13.6px;line-height:1.85;margin:22px 0 28px;border-right:4px solid #0a9d8a;
}
pre code{background:none;color:inherit;padding:0;font-size:inherit;display:block;white-space:pre}

/* Blockquote = principle callout */
blockquote{
  margin:26px 0;padding:22px 26px;background:var(--notebg);
  border-right:5px solid var(--accent);border-radius:0 10px 10px 0;
  color:#12334f;font-size:16.5px;line-height:1.9;
}
blockquote p{margin:0 0 10px}
blockquote p:last-child{margin:0}
blockquote strong{color:#08243d}

/* HR as section divider */
hr{border:none;height:1px;background:linear-gradient(to left,transparent,var(--line),transparent);margin:56px 0}

/* Checkboxes line */
li:has(> input[type=checkbox]){list-style:none;margin-right:-20px}

/* Emphasis note (last italic paragraph) */
em{color:var(--ink2)}

/* Responsive */
@media (max-width:760px){
  body{font-size:15.5px}
  .page{padding:0 16px 60px}
  .cover{margin:0 -16px 40px;padding:44px 24px 40px}
  .cover h1{font-size:30px}
  .cover h2{font-size:17px}
  h1{font-size:26px;margin-top:52px}
  h2{font-size:21px;margin-top:40px}
  table{font-size:13.4px}
}

/* Print */
@media print{
  body{font-size:10.5pt;line-height:1.65}
  .page{max-width:none;padding:0}
  .cover{margin:0 0 24pt;padding:32pt 24pt}
  h1{page-break-after:avoid;break-after:avoid;margin-top:24pt}
  h2,h3,h4{page-break-after:avoid;break-after:avoid}
  .tbl,pre,blockquote,table{page-break-inside:avoid;break-inside:avoid}
  thead th{position:static}
  tbody tr:nth-child(even){background:#f6f8fb !important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  thead th{background:#0c2340 !important;-webkit-print-color-adjust:exact;print-color-adjust:exact;color:#fff !important}
  .cover{background:#0c2340 !important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  a{color:inherit;text-decoration:none}
}
"""

COVER = """
<div class="cover">
  <p class="kicker">تحليل + إعادة صياغة مفهوم</p>
  <h1>OPPORTUNITY FACTORY</h1>
  <h2>الفكرة · آلية العمل · الصلاحيات</h2>
  <div class="tagline">
    منصة تُنتج <strong>قرارات اقتصادية قابلة للتوقيع</strong> — لا تقارير.<br>
    تحوّل البيانات والأدلة إلى قرار واحد محدد، مربوط بدليل قابل للتتبع، وحساب قابل لإعادة الإنتاج، وحدود مسؤولية معلنة.
  </div>
  <div class="meta">
    <span>مبني على الوثيقة المرجعية · 200 صفحة · 7 أجزاء</span>
    <span>OF-MB-SRS-001 … OF-LCRG-007</span>
    <span>الإصدار 2.0</span>
    <span>8 نوفمبر 2026</span>
  </div>
</div>
"""

# Insert TOC after cover
def build_toc(h):
    items = re.findall(r'<h([12])>(.*?)</h\1>', h)
    out = ['<nav class="toc"><h2 style="margin-top:0">المحتويات</h2><ol>']
    for lvl, txt in items:
        clean = re.sub(r'<[^>]+>', '', txt)
        anchor = re.sub(r'[^0-9A-Za-z\u0600-\u06FF]+', '-', clean).strip('-')
        cls = 'lvl1' if lvl == '1' else 'lvl2'
        out.append(f'<li class="{cls}"><a href="#{anchor}">{clean}</a></li>')
    out.append('</ol></nav>')
    return ''.join(out)

# add ids to headings
def add_ids(h):
    def repl(m):
        lvl, txt = m.group(1), m.group(2)
        clean = re.sub(r'<[^>]+>', '', txt)
        anchor = re.sub(r'[^0-9A-Za-z\u0600-\u06FF]+', '-', clean).strip('-')
        return f'<h{lvl} id="{anchor}">{txt}</h{lvl}>'
    return re.sub(r'<h([12])>(.*?)</h\1>', repl, h)

body = add_ids(html_body)
toc = build_toc(html_body)

TOC_CSS = """
.toc{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:28px 32px;margin:0 0 48px}
.toc h2{font-size:20px;margin:0 0 16px;color:var(--ink)}
.toc h2::before{display:none}
.toc ol{list-style:none;padding:0;margin:0;columns:2;column-gap:36px}
.toc li{margin:0 0 7px;font-size:14.5px;line-height:1.6}
.toc li.lvl1{font-weight:700;color:var(--ink);margin-top:14px;break-after:avoid}
.toc li.lvl1:first-child{margin-top:0}
.toc li.lvl2{margin-right:14px;font-size:13.8px;color:var(--muted)}
.toc a{color:inherit;text-decoration:none;border-bottom:1px solid transparent;transition:.15s}
.toc a:hover{color:var(--accent);border-bottom-color:var(--accent)}
@media (max-width:760px){.toc ol{columns:1}.toc{padding:22px}}
"""

HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPPORTUNITY FACTORY — إعادة صياغة المفهوم</title>
<style>{CSS}{TOC_CSS}</style>
</head>
<body>
<div class="page">
{COVER}
{toc}
{body}
</div>
</body>
</html>"""

(ROOT / 'OPPORTUNITY_FACTORY_Concept_v2.html').write_text(HTML, encoding='utf-8')
print('written', len(HTML), 'bytes')
