#!/usr/bin/env python3
"""フォルダ内の Markdown を HTML に変換し、index.html（一覧）を作る。

使い方:
    python3 scripts/md_to_html.py 261019
    python3 scripts/md_to_html.py 261019 --title "261019 調査ノート"

- <名前>.md → <名前>.html（同じフォルダに出力。md は残す）
- index.html を作る（各ノートの題名、出典、検証日を抜き出して一覧にする）
- 同じフォルダの .md へのリンクは .html に書き換える。ほかのフォルダへのリンクは、そのまま
- 依存: Python 3 と markdown（pip install markdown）。外部の通信や CDN は使わない
"""
import argparse
import html
import re
import sys
from pathlib import Path

import markdown

CSS = """
:root{--bg:#fff;--fg:#1f2328;--muted:#59636e;--line:#d1d9e0;--soft:#f6f8fa;--link:#0969da;--accent:#0969da;--code:#eff1f3;--quote:#d1d9e0}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--line:#3d444d;--soft:#151b23;--link:#4493f8;--accent:#4493f8;--code:#262c36;--quote:#3d444d}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 -apple-system,BlinkMacSystemFont,"Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,"Segoe UI",sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:24px 16px 80px}
nav.top{font-size:14px;margin-bottom:16px}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
h1,h2,h3,h4{line-height:1.4;margin:1.8em 0 .6em;scroll-margin-top:16px}
h1{font-size:1.7rem;margin-top:.4em;padding-bottom:.3em;border-bottom:1px solid var(--line)}
h2{font-size:1.4rem;padding-bottom:.25em;border-bottom:1px solid var(--line)}
h3{font-size:1.15rem}h4{font-size:1rem}
p,ul,ol,table,pre,blockquote{margin:0 0 1em}
ul,ol{padding-left:1.6em}li>ul,li>ol{margin:.2em 0}
code{background:var(--code);padding:.15em .4em;border-radius:5px;font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;word-break:break-word}
pre{background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;line-height:1.5}
pre code{background:none;padding:0;font-size:.85em;word-break:normal}
blockquote{margin-left:0;padding:.2em 1em;border-left:4px solid var(--quote);color:var(--muted);background:var(--soft);border-radius:0 6px 6px 0}
blockquote p:last-child{margin-bottom:0}
.tablewrap{overflow-x:auto;margin:0 0 1em;border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:.92em;margin:0}
th,td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:7px 11px;vertical-align:top;text-align:left}
th:last-child,td:last-child{border-right:0}tr:last-child td{border-bottom:0}
th{background:var(--soft);white-space:nowrap}
td{min-width:6em}
hr{border:0;border-top:1px solid var(--line);margin:2em 0}
details.toc{background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin:0 0 1.4em}
details.toc summary{cursor:pointer;font-weight:600}
details.toc ul{list-style:none;padding-left:1em;margin:.3em 0}
details.toc>ul{padding-left:0}details.toc li{margin:.1em 0}
.meta{color:var(--muted);font-size:.92em}
footer{margin-top:3em;color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:12px}
/* index */
.cards{display:grid;gap:12px;padding:0;list-style:none;margin:1.2em 0}
.card{border:1px solid var(--line);border-radius:10px;padding:14px 16px;background:var(--soft)}
.card a.t{font-weight:700;font-size:1.05rem}
.card .m{color:var(--muted);font-size:.88em;margin-top:4px}
.card .n{color:var(--accent);font-size:.8em;font-weight:600;margin-right:.5em}
@media (max-width:600px){body{font-size:15px}.wrap{padding:16px 12px 60px}}
"""

FENCE = re.compile(r"^(```|~~~)")


def pre_markdown(text: str) -> str:
    """markdown ライブラリにない取り消し線を <del> にする（コードの外だけ）。"""
    out, fenced = [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            line = re.sub(r"(?<![`~])~~(?!\s)(.+?)(?<!\s)~~(?![`~])", r"<del>\1</del>", line)
        out.append(line)
    return "\n".join(out)


TAG = re.compile(r"(<[^>]+>)")
BARE_URL = re.compile(r"(https?://[^\s<>\"')）」]+[^\s<>\"')）」.,;:、。])")


def autolink(body: str) -> str:
    """リンクになっていない URL を、リンクにする（a・code・pre の中は除く）。"""
    out, depth = [], 0
    for part in TAG.split(body):
        if TAG.fullmatch(part):
            m = re.match(r"<(/?)(a|code|pre)\b", part)
            if m:
                depth += -1 if m.group(1) else 1
                depth = max(depth, 0)
            out.append(part)
        elif depth == 0:
            out.append(BARE_URL.sub(lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>', part))
        else:
            out.append(part)
    return "".join(out)


def fix_links(body: str, folder: Path, report: list, src: str) -> str:
    """同じフォルダの .md へのリンクを .html にする。リンク先がなければ、報告する。"""
    def repl(m):
        href = m.group(1)
        if re.match(r"^[a-z][a-z0-9+.-]*:", href) or href.startswith("#"):
            return m.group(0)
        path, _, frag = href.partition("#")
        target = (folder / path).resolve() if path else None
        if path and not target.exists():
            report.append(f"{src}: リンク先がない -> {href}")
        if path.endswith(".md") and "/" not in path:
            path = path[:-3] + ".html"
        return f'href="{path}{"#" + frag if frag else ""}"'
    return re.sub(r'href="([^"]*)"', repl, body)


def wrap_tables(body: str) -> str:
    body = body.replace("<table>", '<div class="tablewrap"><table>')
    return body.replace("</table>", "</table></div>")


def render_toc(tokens, level=0) -> str:
    items = []
    for t in tokens:
        if t["level"] > 3:
            continue
        sub = render_toc(t["children"], level + 1) if t["children"] else ""
        items.append(f'<li><a href="#{t["id"]}">{html.escape(t["name"])}</a>{sub}</li>')
    return f"<ul>{''.join(items)}</ul>" if items else ""


def page(title: str, body: str, nav: str, toc: str = "") -> str:
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
{nav}
{toc}
<main>
{body}
</main>
</div>
</body>
</html>
"""


def meta_value(text: str, key: str, limit: int = 70) -> str:
    """冒頭（最初の ## より前）の「- キー: 値」を取り出す。長いものは切り詰める。"""
    head = re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]
    m = re.search(rf"^- {key}:\s*(.+)$", head, re.M)
    if not m:
        return ""
    v = clean_inline(m.group(1).strip())
    return v if len(v) <= limit else v[: limit - 1] + "…"


def clean_inline(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"[`*]", "", s)


def convert(folder: Path, index_title: str) -> int:
    md_files = sorted(p for p in folder.glob("*.md"))
    if not md_files:
        print("md がありません", file=sys.stderr)
        return 1
    report, cards = [], []
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        md = markdown.Markdown(
            extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
            extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}},
        )
        body = md.convert(pre_markdown(text))
        body = fix_links(autolink(body), folder, report, md_path.name)
        body = wrap_tables(body)
        h1 = re.search(r"^# (.+)$", text, re.M)
        title = clean_inline(h1.group(1)) if h1 else md_path.stem
        toc_html = ""
        if len(md.toc_tokens) and any(t["children"] for t in md.toc_tokens) or len(md.toc_tokens) > 1:
            # h1 を除いた、h2・h3 の目次
            tokens = md.toc_tokens[0]["children"] if len(md.toc_tokens) == 1 and md.toc_tokens[0]["level"] == 1 else md.toc_tokens
            inner = render_toc(tokens)
            if inner:
                toc_html = f'<details class="toc"><summary>目次</summary>{inner}</details>'
        nav = '<nav class="top"><a href="index.html">← 一覧へ</a></nav>'
        out = md_path.with_suffix(".html")
        out.write_text(page(title, body, nav, toc_html), encoding="utf-8")
        cards.append((md_path.name, out.name, title,
                      meta_value(text, "出典"), (re.findall(r"\d{4}-\d{2}-\d{2}", meta_value(text, "検証日", 200)) or [""])[0], meta_value(text, "公開日", 40)))
        print(f"{md_path.name} -> {out.name}")

    items = []
    for i, (mdn, htmln, title, src, ver, pub) in enumerate(cards, 1):
        m = " ／ ".join(x for x in [
            f"出典: {src}" if src else "",
            f"公開日: {pub}" if pub else "",
            f"検証日: {ver}" if ver else ""] if x)
        items.append(
            f'<li class="card"><div><span class="n">{i:02d}</span>'
            f'<a class="t" href="{htmln}">{html.escape(title)}</a></div>'
            f'<div class="m">{html.escape(m)}</div>'
            f'<div class="m"><a href="{htmln}">HTML</a> ・ <a href="{mdn}">Markdown</a></div></li>')
    body = (f"<h1>{html.escape(index_title)}</h1>"
            f'<p class="meta">{len(cards)} 件のノート。各ノートは、Markdown から HTML に変換したもの。</p>'
            f'<ul class="cards">{"".join(items)}</ul>')
    (folder / "index.html").write_text(page(index_title, body, ""), encoding="utf-8")
    print("index.html を作成")
    for r in report:
        print("警告:", r)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--title", default=None)
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    if not folder.is_dir():
        print(f"フォルダがありません: {folder}", file=sys.stderr)
        return 1
    return convert(folder, a.title or f"{folder.name} 調査ノート")


if __name__ == "__main__":
    sys.exit(main())
