# html のノートを、同じフォルダの md にする（既に同名の md があるもの、slide*.html は飛ばす）。
# 使い方：python3 html_to_md.py <playbook のフォルダ>   要：pip install markdownify beautifulsoup4
# 機械的な変換。表の崩れ、画像の抜け、JavaScript が作る表（変換できない）は、人が見て直す。上書きはしない（既存の md は飛ばす）
import os, re, sys, json
from bs4 import BeautifulSoup
from markdownify import MarkdownConverter

ROOT = sys.argv[1]
SKIP_SLIDE = re.compile(r'(^|/)slide[^/]*\.html$')
SKIP_NAMES = {'15_readiness-check-tool.html'}

class C(MarkdownConverter):
    def convert_table(self, el, text, parent_tags=None):  # keep GFM tables
        return super().convert_table(el, text, parent_tags) if hasattr(super(), 'convert_table') else text

targets = []
for r, _, fs in os.walk(ROOT):
    for f in sorted(fs):
        if not f.endswith('.html'): continue
        p = os.path.join(r, f)
        rel = os.path.relpath(p, ROOT)
        if SKIP_SLIDE.search(rel) or f in SKIP_NAMES: continue
        if os.path.exists(p[:-5] + '.md'): continue
        targets.append(p)
targets_md = {t[:-5] + '.md' for t in targets}

def fix_href(base, href):
    if re.match(r'^(https?:|mailto:|#)', href): return href
    m = re.match(r'^([^#?]*)\.html(.*)$', href)
    if not m: return href
    tgt = os.path.normpath(os.path.join(os.path.dirname(base), m.group(1) + '.md'))
    return (m.group(1) + '.md' + m.group(2)) if (tgt in targets_md or os.path.exists(tgt)) else href

stats = []
for p in targets:
    soup = BeautifulSoup(open(p, encoding='utf-8').read(), 'html.parser')
    for t in soup(['script', 'style', 'noscript', 'svg', 'button', 'input', 'select', 'form']): t.decompose()
    for t in soup.select('nav.top, nav, header.site, footer'): t.decompose()
    title = (soup.title.string if soup.title and soup.title.string else '').strip()
    body = soup.select_one('main') or soup.select_one('.wrap') or soup.body or soup
    for a in body.find_all('a', href=True): a['href'] = fix_href(p, a['href'])
    md = MarkdownConverter(heading_style='ATX', bullets='-', code_language='').convert_soup(body)
    md = re.sub(r'[ \t]+\n', '\n', md); md = re.sub(r'\n{3,}', '\n\n', md).strip() + '\n'
    if not re.match(r'^#\s', md) and title: md = f'# {title}\n\n' + md
    name = os.path.basename(p)
    md = md.replace('\n', f'\n\n> 原本：同じフォルダの `{name}` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。\n', 1) if md.startswith('#') else md
    open(p[:-5] + '.md', 'w', encoding='utf-8').write(md)
    stats.append((os.path.relpath(p, ROOT), len(md)))
for s in stats: print(*s)
print(len(stats))
