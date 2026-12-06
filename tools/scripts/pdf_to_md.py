#!/usr/bin/env python3
"""PDF を Markdown に変換する。

調査ノートの出典PDF（記事をブラウザから「印刷 → PDF」したもの）を、
読める・grep できる Markdown に落とすことを主目的とする。

    python3 scripts/pdf_to_md.py <フォルダ>/*.pdf
    python3 scripts/pdf_to_md.py <フォルダ>/            # ディレクトリ内を一括
    python3 scripts/pdf_to_md.py a.pdf -o out/      # 出力先を指定
    python3 scripts/pdf_to_md.py a.pdf --stdout     # 標準出力へ
    python3 scripts/pdf_to_md.py a.pdf --images     # 画像も抽出して埋め込む
    python3 scripts/pdf_to_md.py a.pdf --raw        # 整形せず素のテキスト

やっていること
  1. 抽出   pdfplumber で1行ずつ、文字サイズとフォント名つきで取り出す
  2. 除去   全ページに繰り返し出る行（ヘッダ・フッタ）を自動検出して落とす
  3. 復元   文字サイズから見出し階層、等幅フォントからコードブロックを復元する
  4. 整形   折り返しで切れた行をつなぎ、箇条書き・引用を Markdown にする

スキャンPDF（画像のみ）には対応しない。文字が抽出できない場合はその旨を表示する。
"""
from __future__ import annotations

import argparse
import io
import os
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime

# ---------------------------------------------------------------- 設定

# 「印刷 → PDF」で紛れ込むサイトの定型文言。完全一致した行を落とす。
# 案件やサイトが変われば増える。増やすときはここだけ触る。
NOISE_EXACT = {
    "Open in app", "Sign up", "Sign in", "Sign up for free", "Get started",
    "Follow", "Follow publication", "Member-only story", "Listen", "Share",
    "Upgrade now", "Write", "Search", "Notifications",
}
NOISE_PATTERNS = [
    re.compile(r"^\s*\d+\s*/\s*\d+\s*$"),          # 3/15
    re.compile(r"^\s*[-–—]\s*\d+\s*[-–—]\s*$"),     # - 3 -
    re.compile(r"^\s*Page\s+\d+(\s+of\s+\d+)?\s*$", re.I),
    re.compile(r"^https?://\S+$"),                  # 印刷時に入るURL行
    re.compile(r"^\s*$"),
]

# 行の途中に混ざる定型文言。行から取り除き、残りが短ければ行ごと落とす。
NOISE_PHRASES = [
    "Access to everything.", "Now 30% off.", "Upgrade now", "Follow publication",
    "This member-only story is on us.", "Member-only story", "Open in app",
    "Sign up for free", "Okay, got it", "Repost to your network.",
    "recommended stories with your followers.", "A new and easy way to share your",
]

MONO_HINTS = ("mono", "courier", "consol", "menlo", "code", "typewriter")
BOLD_HINTS = ("bold", "black", "heavy", "semib", "demi")

# 折り返しの継続とみなさない行末（文の終わり）
SENTENCE_END = re.compile(r"[.!?:;。！？：；」』）\)]\s*$")
# 箇条書きの行頭
BULLET = re.compile(r"^\s*([-*•·▪‣]|\d+[.)]|[a-zA-Z][.)])\s+")


# ---------------------------------------------------------------- 抽出

# ブラウザの「印刷 → PDF」は、「日」「用」などを、部首の文字（康熙部首 U+2F00〜2FDF、部首補助 U+2E80〜2EFF）で
# 持つことがある。見た目は同じでも別の文字なので、検索で「到着日」が「到着⽇」に一致しない。
# その範囲の文字だけを、NFKC で通常の漢字に直す（全角英数などは、そのまま残す）
_RADICALS = re.compile("[\u2e80-\u2eff\u2f00-\u2fdf]")


def fix_radicals(text):
    return _RADICALS.sub(lambda m: unicodedata.normalize("NFKC", m.group()), text)


def extract_lines(path):
    """[(page_no, [(text, size, fontname), ...]), ...] を返す。"""
    try:
        import pdfplumber
    except ImportError:
        sys.exit("pdfplumber が必要です:  pip install pdfplumber")

    pages = []
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            words = page.extract_words(extra_attrs=["size", "fontname"], use_text_flow=False)
            # 同じ行（top がほぼ同じ）にまとめる
            rows = {}
            for w in words:
                key = round(w["top"] / 3)          # 3pt 単位で丸めて同一行とみなす
                rows.setdefault(key, []).append(w)
            lines = []
            for key in sorted(rows):
                ws = sorted(rows[key], key=lambda w: w["x0"])
                text = fix_radicals(" ".join(w["text"] for w in ws)).strip()
                if not text:
                    continue
                size = max(round(w["size"], 1) for w in ws)
                font = Counter(w["fontname"] for w in ws).most_common(1)[0][0]
                lines.append((text, size, font))
            pages.append((pno, lines))
    return pages


# ---------------------------------------------------------------- 除去

def _norm(s):
    """繰り返し判定用の正規化。数字とURLは伏せる（ページ番号・日時の差を吸収）。"""
    s = re.sub(r"https?://\S+", "<url>", s)
    return re.sub(r"\d+", "#", s).strip()


def find_repeated(pages, edge=3, ratio=0.5):
    """各ページの上下 edge 行のうち、ratio 以上のページに出る行を返す。"""
    if len(pages) < 3:
        return set()
    counter = Counter()
    for _, lines in pages:
        seen = set()
        for text, _, _ in lines[:edge] + lines[-edge:]:
            seen.add(_norm(text))
        counter.update(seen)
    threshold = max(2, int(len(pages) * ratio))
    return {k for k, v in counter.items() if v >= threshold and k}


def strip_phrases(text):
    """行に混ざった定型文言を取り除く。残りが短ければ空文字を返す（＝行ごと落とす）。"""
    original = text
    for ph in NOISE_PHRASES:
        text = text.replace(ph, " ")
    text = re.sub(r"\s{2,}", " ", text).strip()
    if text != original and len(text) < 25:
        return ""
    return text


def is_noise(text, repeated):
    if text.strip() in NOISE_EXACT:
        return True
    if _norm(text) in repeated:
        return True
    return any(p.match(text) for p in NOISE_PATTERNS)


# ---------------------------------------------------------------- 構造の復元

def heading_levels(pages):
    """(フォント, サイズ) の組で行を分類し、見出しの組 → レベルの対応を作る。

    「本文より大きい文字＝見出し」だけでは、ブラウザ印刷のPDFで取りこぼす。
    見出しが本文と同じか小さいサイズで、フォントだけ違うことがあるため、
    サイズではなく **(フォント, サイズ) のまとまり** を単位に判定する。

      ・文字数が最大のまとまり  → 本文
      ・行が短く、出現回数があり、本文より量が少ないまとまり → 見出し候補
      ・候補をサイズの降順に並べて h1..h4 を割り当てる
    """
    stats = {}
    for _, lines in pages:
        for text, size, font in lines:
            k = (font, size)
            st = stats.setdefault(k, {"chars": 0, "count": 0, "lens": []})
            st["chars"] += len(text)
            st["count"] += 1
            st["lens"].append(len(text))

    if not stats:
        return {}, 0

    body_key = max(stats, key=lambda k: stats[k]["chars"])
    body_chars = stats[body_key]["chars"]
    body_font, body_size = body_key

    def median(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2]

    cands = []
    for k, st in stats.items():
        if k == body_key:
            continue
        if st["count"] < 2:                       # 1回きりは判断材料が足りない
            continue
        if median(st["lens"]) > 90:               # 長い行は本文の一種
            continue
        if st["chars"] > body_chars * 0.25:       # 量が多すぎるものは見出しではない
            continue
        font, size = k
        if size < body_size * 0.85:               # 極端に小さいものは注記・キャプション
            continue
        cands.append(k)

    cands.sort(key=lambda k: (-k[1], k[0]))       # サイズ降順
    return {k: min(i + 1, 4) for i, k in enumerate(cands[:4])}, body_size


def is_mono(font):
    f = font.lower()
    return any(h in f for h in MONO_HINTS)


def is_bold(font):
    f = font.lower()
    return any(h in f for h in BOLD_HINTS)


def to_markdown(pages, levels, body_size, keep_pagebreak=False):
    out, buf, in_code, non_mono_run = [], [], False, 0

    def flush():
        """溜めた本文行を、折り返しをつないで1段落にする。"""
        nonlocal buf
        if not buf:
            return
        para = []
        for line in buf:
            if para and not SENTENCE_END.search(para[-1]) and not BULLET.match(line) \
               and not para[-1].endswith("  "):
                # 英単語同士は空白でつなぐ。日本語同士は直結する。
                sep = "" if re.search(r"[ぁ-んァ-ヶ一-龥]$", para[-1]) and \
                            re.match(r"^[ぁ-んァ-ヶ一-龥]", line) else " "
                para[-1] = para[-1] + sep + line
            else:
                para.append(line)
        out.extend(para)
        out.append("")
        buf = []

    for pno, lines in pages:
        if keep_pagebreak and out:
            flush()
            out.append(f"<!-- page {pno} -->")
            out.append("")
        for text, size, font in lines:
            mono = is_mono(font)
            if mono and not in_code:
                flush()
                out.append("```")
                in_code = True
                non_mono_run = 0
            elif mono and in_code:
                non_mono_run = 0
            elif not mono and in_code:
                # 図表の途中に注記が1行挟まる程度では閉じない
                non_mono_run += 1
                if non_mono_run < 2 and len(text) < 80:
                    out.append(text)
                    continue
                out.append("```")
                out.append("")
                in_code = False
                non_mono_run = 0
            if in_code:
                out.append(text)
                continue

            lv = levels.get((font, size))
            # 文字サイズが本文と同じでも、太字の短い行は節見出しとして扱う
            if lv is None and is_bold(font) and 3 <= len(text) <= 120 \
               and not BULLET.match(text) and not SENTENCE_END.search(text):
                lv = (max(levels.values()) + 1) if levels else 2
                lv = min(lv, 4)
            if lv and len(text) < 200:
                flush()
                out.append("#" * lv + " " + text)
                out.append("")
            elif BULLET.match(text):
                flush()
                out.append(re.sub(BULLET, lambda m: "- " if not m.group(1)[0].isdigit()
                                  else m.group(1) + " ", text, count=1))
            else:
                buf.append(text)
    if in_code:
        out.append("```")
    flush()

    # 折り返しで分断された見出し（同じレベルが連続）を1行に戻す
    merged = []
    for line in out:
        m = re.match(r"^(#{1,4}) (.+)$", line)
        if m and merged:
            prev = re.match(r"^(#{1,4}) (.+)$", merged[-1] if merged[-1] else "")
            if prev and prev.group(1) == m.group(1):
                merged[-1] = f"{m.group(1)} {prev.group(2)} {m.group(2)}"
                continue
            if len(merged) >= 2 and merged[-1] == "":
                prev = re.match(r"^(#{1,4}) (.+)$", merged[-2])
                if prev and prev.group(1) == m.group(1) and len(prev.group(2)) < 100:
                    merged[-2] = f"{m.group(1)} {prev.group(2)} {m.group(2)}"
                    merged.pop()
                    continue
        merged.append(line)
    out = merged

    # 空行の連続を1つに畳む
    md, blank = [], False
    for line in out:
        if line == "":
            if blank:
                continue
            blank = True
        else:
            blank = False
        md.append(line)
    return "\n".join(md).strip() + "\n"


# ---------------------------------------------------------------- 画像

def extract_images(path, outdir, stem, max_width=1400, min_kb=8):
    """画像を書き出し、縮小・減色してから [(ページ番号, 相対パス), ...] を返す。

    PDF に埋まっているのは Retina 解像度の原寸画像であることが多く、
    そのまま出すと元のPDFより大きくなる。読める範囲まで落としてから残す。
    """
    import shutil
    import subprocess
    if not shutil.which("pdfimages"):
        print("  ! pdfimages が無いため画像は抽出しません（brew install poppler）", file=sys.stderr)
        return []
    try:
        from PIL import Image
    except ImportError:
        Image = None

    d = os.path.join(outdir, f"{stem}_images")
    os.makedirs(d, exist_ok=True)
    # -p でファイル名にページ番号が入る（img-<page>-<seq>.png）
    subprocess.run(["pdfimages", "-png", "-p", path, os.path.join(d, "img")],
                   check=False, capture_output=True)

    kept = []
    for fn in sorted(f for f in os.listdir(d) if f.endswith(".png")):
        fp = os.path.join(d, fn)
        if os.path.getsize(fp) < min_kb * 1024:      # アイコン・アバター・罫線
            os.remove(fp)
            continue
        if Image is not None:
            try:
                im = Image.open(fp)
                im.load()
                alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                src = im.convert("RGBA") if alpha else im.convert("RGB")
                if src.width > max_width:            # Retina 原寸を落とす
                    h = round(src.height * max_width / src.width)
                    src = src.resize((max_width, h), Image.LANCZOS)
                q = src.quantize(colors=256,
                                 method=Image.FASTOCTREE if alpha else Image.MEDIANCUT)
                buf = io.BytesIO()
                q.save(buf, "PNG", optimize=True)
                if buf.tell() < os.path.getsize(fp):
                    open(fp, "wb").write(buf.getvalue())
            except Exception:
                pass                                  # 変換に失敗しても原本を残す
        m = re.match(r"img-(\d+)-", fn)
        page = int(m.group(1)) if m else 0
        kept.append((page, f"{stem}_images/{fn}"))
    return kept


# ---------------------------------------------------------------- 本体

def convert(path, outdir, args):
    stem = os.path.splitext(os.path.basename(path))[0]
    pages = extract_lines(path)
    chars = sum(len(t) for _, ls in pages for t, _, _ in ls)
    if chars < 50 * len(pages):
        print(f"  ! {os.path.basename(path)}: テキストがほとんど抽出できません。"
              f"スキャンPDFの可能性があります（OCRが必要）", file=sys.stderr)

    if args.raw:
        body = "\n".join(t for _, ls in pages for t, _, _ in ls)
    else:
        repeated = find_repeated(pages)
        cleaned = []
        for pno, ls in pages:
            keep = []
            for t, sz, f in ls:
                if is_noise(t, repeated):
                    continue
                t = strip_phrases(t)
                if t:
                    keep.append((t, sz, f))
            cleaned.append((pno, keep))
        levels, body_size = heading_levels(cleaned)
        body = to_markdown(cleaned, levels, body_size, args.pagebreak)

    imgs = extract_images(path, outdir, stem, args.max_width) if args.images else []
    if imgs:
        body += "\n## 抽出画像\n\n"
        body += "\n\n".join(f"**p{pg}**\n\n![p{pg}]({rel})" for pg, rel in imgs) + "\n"

    front = [
        "---",
        f'source: "{os.path.basename(path)}"',
        f"pages: {len(pages)}",
        f"converted: {datetime.now().strftime('%Y-%m-%d')}",
        "---",
        "",
        f"> 出典PDF: `{os.path.basename(path)}`（{len(pages)}ページ）を機械変換したもの。",
        "> 体裁の崩れは原本を参照してください。",
        "",
    ]
    md = "\n".join(front) + body

    if args.stdout:
        sys.stdout.write(md)
        return None
    dst = os.path.join(outdir, stem + ".md")
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(md)
    return dst


def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in sorted(os.listdir(p))
                    if f.lower().endswith(".pdf")]
        elif p.lower().endswith(".pdf"):
            out.append(p)
        else:
            print(f"  - スキップ（PDFではない）: {p}", file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser(
        description="PDF を Markdown に変換する",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("やっていること")[0].split("\n", 2)[2])
    ap.add_argument("paths", nargs="+", help="PDFファイル、またはPDFを含むディレクトリ")
    ap.add_argument("-o", "--outdir", help="出力先（既定: 元のPDFと同じ場所）")
    ap.add_argument("--stdout", action="store_true", help="ファイルに書かず標準出力へ")
    ap.add_argument("--images", action="store_true", help="画像も抽出して埋め込む")
    ap.add_argument("--max-width", type=int, default=1400,
                    help="抽出画像の最大幅px（既定 1400。超える画像は縮小・減色する）")
    ap.add_argument("--raw", action="store_true", help="整形せず素の抽出結果を出す")
    ap.add_argument("--pagebreak", action="store_true", help="ページ境界をコメントで残す")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        sys.exit("変換対象のPDFがありません")

    for f in files:
        outdir = args.outdir or os.path.dirname(os.path.abspath(f))
        os.makedirs(outdir, exist_ok=True)
        dst = convert(f, outdir, args)
        if dst:
            print(f"  {os.path.basename(f)} → {os.path.relpath(dst)} "
                  f"({os.path.getsize(dst)/1024:.0f}KB)")


if __name__ == "__main__":
    main()
