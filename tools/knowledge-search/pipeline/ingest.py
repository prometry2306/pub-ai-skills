#!/usr/bin/env python3
"""原本（PDF／テキスト）を取り込み、索引用 Markdown の下書きを 20_markdown/_inbox/ に作る。

  ingest.py 資料.pdf                  PDF → 10_sources/pdf/<日付>/ に保管し、Markdown 化して _inbox/ へ
  ingest.py メモ.txt 記事.md          テキスト → 10_sources/text/<日付>/ に保管し、_inbox/ に下書きを作る
  ingest.py x.pdf --date 261011       取得日を指定（既定: 今日）
  ingest.py x.pdf --source https://…  出典URLを front matter に書く

_inbox/ のファイルは索引の対象外。front matter を確認し、内容を整えて 20_markdown/<連番>_<テーマ>/ へ移すと対象になる。
既存の _inbox ファイルは上書きしない。
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

# PDF 変換スクリプト。既定は、この骨格の tools/scripts/pdf_to_md.py（要 pip install pdfplumber）。
# 別の場所のものを使うときは、環境変数 PDF_TO_MD にパスを指定する
PDF_TO_MD = os.environ.get("PDF_TO_MD", os.path.join(os.path.dirname(common.KNOW), "scripts", "pdf_to_md.py"))


def rel(p):
    return os.path.relpath(p, common.ROOT).replace(os.sep, "/")


def keep_original(src, kind, date):
    """原本を 10_sources/<kind>/<日付>/ に保管する（名前は変えない）。"""
    dest_dir = os.path.join(common.SOURCES, kind, date)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, os.path.basename(src))
    if os.path.abspath(src) != os.path.abspath(dest):
        if os.path.exists(dest):
            print("  原本は保管済み: " + rel(dest))
        else:
            shutil.copy2(src, dest)
            print("  原本を保管: " + rel(dest))
    return dest


def slugify(stem):
    s = re.sub(r"\s+", "-", stem.strip())
    s = re.sub(r"[\\/:*?\"<>|]", "", s)
    return s or "untitled"


def first_heading(body, fallback):
    """最初の見出し。無ければ、注記（>）を除いた最初の本文行。それも無ければ fallback。"""
    for ln in body.splitlines():
        m = common.HEADING.match(ln)
        if m:
            return m.group(2)
    for ln in body.splitlines():
        t = ln.strip()
        if t and not t.startswith((">", "---", "|", "```")):
            return t[:80]
    return fallback


def render_front_matter(meta):
    order = ["title", "source", "source_type", "fetched", "lang", "tags", "status"]
    keys = order + [k for k in meta if k not in order]
    lines = []
    for k in keys:
        if k not in meta:
            continue
        v = meta[k]
        lines.append("%s: %s" % (k, "[%s]" % ", ".join(v) if isinstance(v, list) else v))
    return "---\n" + "\n".join(lines) + "\n---\n\n"


def write_draft(md_path, source, source_type, date, lang, body_text, force_title=None):
    """front matter を整えて書き出す。変換ツールが付けた項目（pages 等）は残し、
    source は原本のパス／URL で上書きする。"""
    meta, body = common.parse_front_matter(body_text)
    fetched = datetime.datetime.strptime(date, "%y%m%d").strftime("%Y-%m-%d")
    stem = os.path.splitext(os.path.basename(md_path))[0]
    meta["title"] = force_title or meta.get("title") or first_heading(body, stem)
    meta["source"] = source
    meta["source_type"] = source_type
    meta.setdefault("fetched", fetched)
    meta.setdefault("lang", lang)
    meta.setdefault("tags", [])
    meta.setdefault("status", "unverified")
    text = render_front_matter(meta) + body.lstrip("\n")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def ingest_pdf(src, date, source_url, lang, title):
    if not os.path.isfile(PDF_TO_MD):
        common.die("PDF 変換スクリプトがありません: %s（既定は tools/scripts/pdf_to_md.py。"
                   "別の場所にあるときは、環境変数 PDF_TO_MD に pdf_to_md.py のパスを指定してください）" % PDF_TO_MD)
    dest = keep_original(src, "pdf", date)
    os.makedirs(common.INBOX, exist_ok=True)
    before = set(os.listdir(common.INBOX))
    r = subprocess.run([sys.executable, PDF_TO_MD, dest, "--images", "-o", common.INBOX])
    if r.returncode != 0:
        common.die("PDF の変換に失敗しました: " + src)
    new = sorted(f for f in set(os.listdir(common.INBOX)) - before if f.endswith(".md"))
    if not new:
        common.die("変換後の Markdown が見つかりません（既に同名のファイルがあるか確認してください）")
    for fn in new:
        p = os.path.join(common.INBOX, fn)
        text = open(p, encoding="utf-8").read()
        write_draft(p, source_url or rel(dest), "pdf", date, lang, text, title)
        print("  下書き: " + rel(p))


def ingest_text(src, date, source_url, lang, title):
    ext = os.path.splitext(src)[1].lower()
    if ext == ".srt":
        common.die(".srt は取り込めません。読み用の .txt（または .corrected.txt）を渡してください: " + src)
    dest = keep_original(src, "text", date)
    stem = slugify(re.sub(r"(\.(corrected|ja|en))+$", "", os.path.splitext(os.path.basename(src))[0]))
    md_path = os.path.join(common.INBOX, stem + ".md")
    if os.path.exists(md_path):
        common.die("既にあります（上書きしません）: " + rel(md_path))
    os.makedirs(common.INBOX, exist_ok=True)
    text = open(src, encoding="utf-8").read()
    stype = "video" if re.search(r"^\[\d\d:\d\d:\d\d\]", text, re.M) else \
        ("note" if ext == ".md" else "web")
    write_draft(md_path, source_url or rel(dest), stype, date, lang, text, title)
    print("  下書き: " + rel(md_path))


def main():
    ap = argparse.ArgumentParser(description="原本を取り込み、_inbox/ に Markdown の下書きを作る")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--date", default=datetime.date.today().strftime("%y%m%d"),
                    help="取得日 YYMMDD（既定: 今日）")
    ap.add_argument("--source", help="出典URL（front matter の source に書く）")
    ap.add_argument("--lang", default="ja")
    ap.add_argument("--title", help="タイトル（既定: 最初の見出し、無ければファイル名）")
    a = ap.parse_args()
    if not re.match(r"^\d{6}$", a.date):
        common.die("--date は YYMMDD の6桁で指定してください")
    for f in a.files:
        if not os.path.isfile(f):
            common.die("ファイルがありません: " + f)
        print("取り込み: " + f)
        if f.lower().endswith(".pdf"):
            ingest_pdf(os.path.abspath(f), a.date, a.source, a.lang, a.title)
        else:
            ingest_text(os.path.abspath(f), a.date, a.source, a.lang, a.title)
    print("\n次の手順: _inbox/ の下書きを確認し、tags と status を直して、"
          "20_markdown/<連番>_<テーマ>/ へ移してください。")


if __name__ == "__main__":
    main()
