#!/usr/bin/env python3
"""pptx の機械チェック（標準ライブラリだけ。python-pptx は要らない）。
使い方: check.py <file.pptx> [--profile talk|doc]
  talk（既定）：口頭で説明する資料。1 枚 300 字（表つきは 450 字）まで、文字は 8pt 以上
  doc：読ませる資料（既存の提案資料に近い密度）。1 枚 900 字（表つきは 1200 字）まで、文字は 7pt 以上
測るもの: 枠外のはみ出し、下の余白への食い込み、文字数、最小の文字サイズ、空のプレースホルダー、
         図・表・画像の有無、文字だけの連続、表と文字枠の高さの概算
終了コード: 0 指摘なし / 1 指摘あり / 2 使い方の誤り（警告は、終了コードに影響しない）"""
import math, re, sys, zipfile
from xml.etree import ElementTree as ET

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EMU = 914400
PROFILES = {"talk": (300, 450, 8), "doc": (900, 1200, 7)}
LIM, LIM_TABLE, MIN_PT = PROFILES["talk"]
FOOT_IN, TITLE_MAX = 0.5, 35
LINE_H = 1.5    # 行の高さ（文字サイズの倍率）。1.2、1.35 では、Quick Look の画像より低く出た（2026-12-05、6 枚目で実測：概算 5.03in、画像 5.5in）

def q(tag):
    p, t = tag.split(":"); return "{%s}%s" % (NS[p], t)

def wide(ch):
    return 1.0 if ord(ch) > 0x2E80 or ord(ch) in range(0xFF00, 0xFFF0) else 0.55

def text_lines(text, size_pt, width_in):
    """文字枠の行数の概算（折り返しを数える）"""
    if width_in <= 0: return 1
    cap = width_in * 72.0
    n = 0
    for para in text.split("\n"):
        w = sum(wide(c) for c in para) * size_pt
        n += max(1, math.ceil(w / cap)) if para else 1
    return n

def slide_order(z):
    pres = ET.fromstring(z.read("ppt/presentation.xml"))
    rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
    rid = {r.get("Id"): r.get("Target") for r in rels}
    out = []
    for s in pres.find(q("p:sldIdLst")):
        t = rid[s.get("{%s}id" % NS["r"])]
        out.append("ppt/" + t.lstrip("/").replace("ppt/", "", 1) if not t.startswith("/") else t.lstrip("/"))
    size = pres.find(q("p:sldSz"))
    return out, int(size.get("cx")) / EMU, int(size.get("cy")) / EMU

def main(argv):
    global LIM, LIM_TABLE, MIN_PT
    args = list(argv)
    if "--profile" in args:
        i = args.index("--profile")
        if i + 1 >= len(args) or args[i + 1] not in PROFILES:
            print(__doc__); return 2
        LIM, LIM_TABLE, MIN_PT = PROFILES[args[i + 1]]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__); return 2
    z = zipfile.ZipFile(args[0])
    paths, W, H = slide_order(z)
    total, run, warn = 0, 0, []
    for k, path in enumerate(paths, 1):
        root = ET.fromstring(z.read(path))
        issues = []
        tree = root.find(q("p:cSld")).find(q("p:spTree"))
        chars, has_fig, hasTable, nshape = 0, False, False, 0
        title_text, minpt = "", None
        is_title_slide = False
        for el in tree:
            tag = el.tag.split("}")[1]
            if tag not in ("sp", "graphicFrame", "pic", "cxnSp"): continue
            nv = el.find(".//" + q("p:cNvPr")); name = nv.get("name") if nv is not None else tag
            ph = el.find(".//" + q("p:ph"))
            phtype = ph.get("type") if ph is not None else None
            if phtype == "ctrTitle": is_title_slide = True
            off, ext = el.find(".//" + q("a:off")), el.find(".//" + q("a:ext"))
            box = None
            if off is not None and ext is not None and ext.get("cx"):
                x, y, w, h = int(off.get("x")) / EMU, int(off.get("y")) / EMU, int(ext.get("cx")) / EMU, int(ext.get("cy")) / EMU
                box = (x, y, w, h)
                if x < -0.01 or y < -0.01 or x + w > W + 0.01 or y + h > H + 0.01:
                    issues.append(f"枠の外にはみ出している：{name}")
            text = "".join(t.text or "" for t in el.iter(q("a:t")))
            if tag == "sp" and ph is not None and not text.strip() and phtype not in ("sldNum", "ftr", "dt"):
                issues.append(f"空のプレースホルダー：{name}")
            for rp in list(el.iter(q("a:rPr"))) + list(el.iter(q("a:defRPr"))):
                if rp.get("sz"):
                    pt = int(rp.get("sz")) / 100
                    minpt = pt if minpt is None else min(minpt, pt)
                    if pt < MIN_PT: issues.append(f"文字が小さすぎる（{pt:g}pt）：{name}")
            chars += len(re.sub(r"\s+", "", text))
            if phtype in ("title", "ctrTitle"): title_text = text
            tbl = el.find(".//" + q("a:tbl"))
            if tbl is not None:
                hasTable = has_fig = True
                if box:
                    cols = [int(g.get("w")) / EMU for g in tbl.find(q("a:tblGrid"))]
                    tot = 0.0
                    for tr in tbl.findall(q("a:tr")):
                        rh = int(tr.get("h")) / EMU
                        mx = 0.0
                        for ci, tc in enumerate(tr.findall(q("a:tc"))):
                            szs = [int(r.get("sz")) / 100 for r in tc.iter(q("a:rPr")) if r.get("sz")]
                            sz = max(szs) if szs else 10
                            tx = "\n".join("".join(t.text or "" for t in p.iter(q("a:t"))) for p in tc.iter(q("a:p")))
                            n = text_lines(tx, sz, (cols[ci] if ci < len(cols) else 1) - 0.1)
                            mx = max(mx, n * sz * LINE_H / 72 + 0.08)
                        tot += max(rh, mx)
                    if box[1] + tot > H - FOOT_IN:
                        issues.append(f"表が下の余白に食い込む見込み（概算の下端 {box[1] + tot:.2f}in／上限 {H - FOOT_IN:.2f}in）")
            elif tag == "sp" and ph is None and box:
                sz = 18.0
                szs = [int(r.get("sz")) / 100 for r in el.iter(q("a:rPr")) if r.get("sz")]
                if szs: sz = max(szs)
                if text.strip():
                    n = text_lines("\n".join("".join(t.text or "" for t in p.iter(q("a:t"))) for p in el.iter(q("a:p"))), sz, box[2] - 0.2)
                    need = n * sz * LINE_H / 72 + 0.1
                    if need > box[3] + 0.25 and box[1] + need > H - FOOT_IN:
                        issues.append(f"文字枠が、下の余白に食い込む見込み：{name}")
                    elif need > box[3] + 0.25:
                        warn.append(f"{k} 枚目：文字が、枠の高さを超える見込み（枠が自動で伸びる設定か確認）：{name}")
            if tag == "pic": has_fig = True
            if tag == "sp" and ph is None and not text.strip(): pass
            if tag == "sp" and ph is None: nshape += 1
        if nshape >= 2: has_fig = True
        lim = LIM_TABLE if hasTable else LIM
        if chars > lim: issues.append(f"文字数 {chars} が上限 {lim} を超えている")
        if len(title_text) > TITLE_MAX: issues.append(f"タイトルが長い（{len(title_text)} 字。目安 {TITLE_MAX} 字まで）")
        if not is_title_slide and not has_fig:
            run += 1; issues.append("図・表・画像がない")
        else:
            run = 0
        if run == 3: warn.append(f"文字だけのスライドが 3 枚続いている（{k - 2}〜{k} 枚目）")
        total += len(issues)
        label = (title_text or "").strip()[:30]
        print(("OK " if not issues else "NG ") + f"{k} 枚目  {chars} 字  {label}")
        for i in issues: print("      - " + i)
    for w in warn: print("警告：" + w)
    print(f"スライド {len(paths)} 枚、指摘 {total} 件（サイズ {W:.2f}×{H:.2f}in。見た目は測れない）")
    return 1 if total else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
