#!/usr/bin/env python3
"""spec（JSON）から pptx を作る。使い方:
  <python-pptx の入った python> build_pptx.py <spec.json> <出力.pptx> [--template <テンプレート.pptx>] [--only N] [--replace]
  --replace：出力先が、このスクリプトが作ったまま（最終更新者が pptx-build）の pptx なら、作り直す。人が開いて保存したものは、上書きしない
  --only N：N 枚目だけの pptx を作る（見た目の確認用。macOS の qlmanage は、先頭の 1 枚しか画像にできないため）
spec の形は SKILL.md の「spec の書き方」。終了コード: 0 作成 / 1 spec の誤り / 2 使い方・依存の不足"""
import copy, json, sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Emu, Inches, Pt
except ImportError:
    print("python-pptx がない。SKILL.md の「準備」を見て、入れた python で実行する"); sys.exit(2)

MARK = "pptx-build"
TITLE_LAYOUT_HINT = "タイトル スライド"
BODY_LAYOUT_HINT = "タイトルとコンテンツ"
HEAD_FILL, HEAD_FONT, LINE = RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0xBF, 0xC7, 0xD1)
STEP_FILL = RGBColor(0xE8, 0xF0, 0xFD)

def die(msg):
    print("spec の誤り：" + msg); sys.exit(1)

def pick_layout(prs, hint, fallback):
    for l in prs.slide_layouts:
        if hint in l.name:
            return l
    return prs.slide_layouts[fallback if fallback < len(prs.slide_layouts) else 0]

def drop_all_slides(prs):
    ids = prs.slides._sldIdLst
    for sid in list(ids):
        prs.part.drop_rel(sid.rId)
        ids.remove(sid)

def set_ph(slide, idx, text, size=None):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            ph.text_frame.text = text
            if size:
                for p in ph.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(size)
            return True
    return False

def remove_empty_placeholders(slide):
    for ph in list(slide.placeholders):
        if ph.has_text_frame and not ph.text_frame.text.strip():
            ph._element.getparent().remove(ph._element)

def textbox(slide, x, y, w, h, text, size, bold=False, color=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = text if isinstance(text, list) else [text]
    for i, t in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = t; r.font.size = Pt(size); r.font.bold = bold
        if color: r.font.color.rgb = color
    return tb

def add_note(slide, s, width, y):
    if s.get("note"):
        tb = textbox(slide, 0.35, y, width, 0.22, s["note"], 10)
        tb.name = "注記"
        return 0.28
    return 0

def build_table(slide, s, left, top, width, font):
    headers, rows = s["headers"], s["rows"]
    if not headers or not rows: die(f"表のスライドに headers / rows がない：{s.get('title')}")
    n = len(headers)
    for r in rows:
        if len(r) != n: die(f"表の列数が揃っていない：{s.get('title')} の行 {r[:1]}")
    rh = 0.3
    gs = slide.shapes.add_table(len(rows) + 1, n, Inches(left), Inches(top), Inches(width), Inches(rh * (len(rows) + 1)))
    gs.name = "表"
    t = gs.table
    cw = s.get("col_widths")
    tot = sum(cw) if cw else n
    for i in range(n):
        t.columns[i].width = Emu(int(Inches(width) * ((cw[i] if cw else 1) / tot)))
    def fill(cell, text, head):
        cell.text = ""
        tf = cell.text_frame; tf.word_wrap = True
        for k, line in enumerate(str(text).split("\n")):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            r = p.add_run(); r.text = line; r.font.size = Pt(font); r.font.bold = head
            if head: r.font.color.rgb = HEAD_FONT
        cell.margin_left = cell.margin_right = Inches(0.05); cell.margin_top = cell.margin_bottom = Inches(0.03)
        cell.vertical_anchor = MSO_ANCHOR.TOP
        if head:
            cell.fill.solid(); cell.fill.fore_color.rgb = HEAD_FILL
    for j, h in enumerate(headers): fill(t.cell(0, j), h, True)
    for i, r in enumerate(rows, 1):
        for j, v in enumerate(r): fill(t.cell(i, j), v, False)
    return gs

def add_flow(slide, steps, left, top, width):
    n = len(steps); gap = 0.16
    bw = (width - gap * (n - 1)) / n
    for i, st in enumerate(steps):
        label = st["label"] if isinstance(st, dict) else str(st)
        sub = st.get("sub", "") if isinstance(st, dict) else ""
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left + i * (bw + gap)), Inches(top), Inches(bw), Inches(0.7))
        sh.name = f"流れ-{i+1}"
        sh.fill.solid(); sh.fill.fore_color.rgb = STEP_FILL; sh.line.color.rgb = LINE
        tf = sh.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.04)
        for k, line in enumerate([label] + ([sub] if sub else [])):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = line; r.font.size = Pt(9 if k == 0 else 8); r.font.bold = (k == 0)
            r.font.color.rgb = RGBColor(0x10, 0x1B, 0x2E)
        if i < n - 1:
            ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left + i * (bw + gap) + bw + 0.01), Inches(top + 0.28), Inches(gap - 0.02), Inches(0.14))
            ar.name = f"矢印-{i+1}"; ar.fill.solid(); ar.fill.fore_color.rgb = LINE; ar.line.fill.background()

def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    spec_p, out_p = Path(argv[0]), Path(argv[1])
    tpl = None
    if "--template" in argv:
        tpl = Path(argv[argv.index("--template") + 1])
        if not tpl.is_file(): print(f"テンプレートがない：{tpl}"); return 2
    try:
        spec = json.loads(spec_p.read_text(encoding="utf-8"))
    except Exception as e:
        die(f"JSON として読めない：{e}")
    if out_p.exists():
        ok = False
        if "--replace" in argv:
            try:
                ok = Presentation(str(out_p)).core_properties.last_modified_by == MARK
            except Exception:
                ok = False
        if not ok:
            print(f"出力先に同名のファイルがある。上書きしない（--replace は、このスクリプトが作ったままのものだけ）：{out_p}"); return 2
    prs = Presentation(str(tpl)) if tpl else Presentation()
    if tpl:
        drop_all_slides(prs)
    else:
        prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    W = prs.slide_width / 914400
    title_l = pick_layout(prs, TITLE_LAYOUT_HINT, 0)
    body_l = pick_layout(prs, BODY_LAYOUT_HINT, 1)
    slides = spec.get("slides")
    if not slides: die("slides がない")
    if "--only" in argv:
        n = int(argv[argv.index("--only") + 1])
        if not 1 <= n <= len(slides): die(f"--only は 1〜{len(slides)}")
        slides = [slides[n - 1]]
    cw = W - 0.7
    for k, s in enumerate(slides, 1):
        kind = s.get("kind")
        if kind not in ("title", "bullets", "table", "flow", "image"): die(f"{k} 枚目：kind は title / bullets / table / flow / image：{kind}")
        if not s.get("title"): die(f"{k} 枚目：title がない")
        if kind == "title":
            sl = prs.slides.add_slide(title_l)
            set_ph(sl, 0, s["title"])
            if s.get("subtitle"): set_ph(sl, 1, s["subtitle"])
            if s.get("org"): textbox(sl, 0.36, 0.39, W - 0.7, 0.4, s["org"], 15)
            if s.get("date"): textbox(sl, 0.36, 3.1, W - 0.7, 0.31, s["date"], 15)
            remove_empty_placeholders(sl)
            continue
        sl = prs.slides.add_slide(body_l)
        set_ph(sl, 0, s["title"])
        if s.get("subtitle"): set_ph(sl, 1, s["subtitle"], 14)
        remove_empty_placeholders(sl)
        y = 1.2
        y += add_note(sl, s, cw, y)
        top = y + 0.06
        if kind == "bullets":
            tb = textbox(sl, 0.35, top, cw, 3.4, ["・" + b for b in (s.get("bullets") or die(f"{k} 枚目：bullets がない"))], s.get("font", 14))
            tb.name = "本文"
            for p in tb.text_frame.paragraphs: p.space_after = Pt(6)
        elif kind == "table":
            build_table(sl, s, 0.35, top, cw, s.get("font", 9))
        elif kind == "flow":
            add_flow(sl, s.get("steps") or die(f"{k} 枚目：steps がない"), 0.35, top, cw)
            if s.get("headers"): build_table(sl, s, 0.35, top + 0.85, cw, s.get("font", 9))
        elif kind == "image":
            ip = Path(s.get("path", ""))
            if not ip.is_file(): die(f"{k} 枚目：画像がない：{ip}")
            pic = sl.shapes.add_picture(str(ip), Inches(0.35), Inches(top))
            maxw, maxh = cw, (prs.slide_height / 914400) - top - 0.5
            sc = min(maxw / (pic.width / 914400), maxh / (pic.height / 914400), 1.0)
            pic.width, pic.height = int(pic.width * sc), int(pic.height * sc)
            pic.name = "図"
        if s.get("notes"):
            ntf = sl.notes_slide.notes_text_frame
            if ntf is None:
                print(f"注意：{k} 枚目：テンプレートのノートに、本文の枠がないため、スピーカーノートを入れなかった")
            else:
                ntf.text = s["notes"]
    prs.core_properties.last_modified_by = MARK
    out_p.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_p))
    print(f"作成：{out_p}（{len(slides)} 枚、{'テンプレートあり' if tpl else 'テンプレートなし'}）")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
