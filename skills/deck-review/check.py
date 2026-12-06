#!/usr/bin/env python3
"""既存の資料（pptx、slide html）の、骨格を取り出して、見出しの縦読みと、形の点検材料を出す。読み取りのみ（標準ライブラリだけ）。

使い方: check.py <資料.pptx|資料.html> [--layout] [--profile talk|doc]
  --layout  既存の検査（pptx は pptx-build/check.py、html は slide-html/check.py）も続けて実行し、最後の 1 行を出す
出力:
  1 見出しの縦読み（スライド番号、見出し）。話の筋が通るかは、人（と Claude）が読んで判断する
  2 スライドごとの表（字数、図・表・画像の有無、箇条書きの数）
  3 候補（機械で見つかる範囲）
     C1 見出しが、名詞だけの題の形（「〜について」「概要」「まとめ」「一覧」など）。主張の文でない疑い
     C2 同じ見出しが、2 回以上
     C3 仮の文字（○○、XXX、TBD、ダミー、Lorem、要確認、サンプル）が残っている
     C4 ほぼ空のスライド（本文 10 字未満で、図・表・画像もない）
     C5 箇条書きの 1 項目が 50 字を超える、または句点で終わる
     C6 番号が 0 で埋まっている（01、02）
     C7 文字だけのスライドが、3 枚以上続く
終了コード: 0 = 候補なし、1 = 候補あり（候補は、直す対象とは限らない）、2 = 使い方の誤り
"""
import re, subprocess, sys, zipfile, html as H
from pathlib import Path
from xml.etree import ElementTree as ET

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PLACE = ["○○", "XXX", "xxx", "TBD", "ダミー", "Lorem", "要確認", "サンプル", "△△"]
NOUN_END = re.compile(r"(について|とは|概要|まとめ|一覧|の件|について（.*）|背景|目的|課題|方針|まとめ)$")


def pptx_slides(path):
    z = zipfile.ZipFile(path)
    pres = ET.fromstring(z.read("ppt/presentation.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))}
    out = []
    for s in pres.find(P + "sldIdLst"):
        t = rels[s.get(R + "id")]
        name = t.lstrip("/") if t.startswith("/") else "ppt/" + t.replace("ppt/", "", 1)
        root = ET.fromstring(z.read(name))
        title, paras, fig = "", [], 0
        for sp in root.iter(P + "sp"):
            ph = sp.find(".//" + P + "ph")
            ps = ["".join(t.text or "" for t in p.iter(A + "t")).strip() for p in sp.iter(A + "p")]
            ps = [x for x in ps if x]
            if ph is not None and ph.get("type") in ("title", "ctrTitle") and not title:
                title = " ".join(ps)
            else:
                paras += ps
        fig = sum(1 for _ in root.iter(P + "pic")) + sum(1 for _ in root.iter(A + "tbl")) + sum(1 for _ in root.iter(P + "cxnSp"))
        fig += sum(1 for g in root.iter(P + "graphicFrame") if g.find(".//" + A + "tbl") is None)
        if not title and paras:
            title = paras.pop(0)
        out.append({"title": title, "paras": paras, "fig": fig, "bullets": paras})
    return out


def html_slides(path):
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"<section[^>]*class=\"[^\"]*\bslide\b[^\"]*\"[^>]*>", t)[1:]
    out = []
    for s in parts:
        s = s.split("</section>")[0]
        s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
        m = re.search(r"<h[12][^>]*>(.*?)</h[12]>", s, re.S)
        title = H.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
        fig = len(re.findall(r"<svg|<table|<img", s))
        lis = [H.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<li[^>]*>(.*?)</li>", s, re.S)]
        body = re.sub(r"<svg.*?</svg>", "", s, flags=re.S)
        body = H.unescape(re.sub(r"<[^>]+>", " ", body.replace(m.group(0), "") if m else body))
        paras = [x.strip() for x in re.split(r"\s{2,}|\n", body) if x.strip()]
        out.append({"title": title, "paras": paras, "fig": fig, "bullets": lis})
    return out


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__); sys.exit(2)
    path, layout = a[0], "--layout" in a
    profile = a[a.index("--profile") + 1] if "--profile" in a else "doc"
    p = Path(path)
    if not p.exists():
        print(f"見つかりません: {path}"); sys.exit(2)
    if p.suffix == ".pptx": sl = pptx_slides(p)
    elif p.suffix in (".html", ".htm"): sl = html_slides(p)
    else:
        print("pptx か html を渡してください"); sys.exit(2)
    if not sl:
        print("スライドが見つかりません"); sys.exit(2)

    print(f"== {p.name}（{len(sl)} 枚）\n\n### 1 見出しの縦読み")
    for i, s in enumerate(sl, 1): print(f"{i}. {s['title'] or '（見出しなし）'}")
    print("\n### 2 スライドごと\n| # | 字数 | 図表 | 箇条書き |\n|---|---|---|---|")
    C = []
    seen, run, c5 = {}, 0, []
    for i, s in enumerate(sl, 1):
        n = sum(len(x.replace(" ", "")) for x in s["paras"]) + len((s["title"] or ""))
        body = n - len(s["title"] or "")
        print(f"| {i} | {n} | {s['fig']} | {len(s['bullets'])} |")
        t = s["title"]
        if i > 1 and t and NOUN_END.search(t.strip()): C.append(f"C1 {i} 枚目：見出しが題の形（{t[:30]}）")
        if t: seen.setdefault(re.sub(r"\s", "", t), []).append(i)
        for w in PLACE:
            if any(w in x for x in s["paras"] + [t or ""]): C.append(f"C3 {i} 枚目：仮の文字「{w}」"); break
        if i > 1 and body < 10 and s["fig"] == 0: C.append(f"C4 {i} 枚目：ほぼ空（本文 {body} 字、図表なし）")
        for b in s["bullets"]:
            if len(b) > 50 or b.endswith("。"):
                c5.append(i); break
        if re.match(r"^0\d\b", t or ""): C.append(f"C6 {i} 枚目：番号が 0 埋め（{t[:10]}）")
        run = run + 1 if (s["fig"] == 0 and i > 1) else 0
        if run == 3: C.append(f"C7 {i-2}〜{i} 枚目：文字だけが 3 枚続く")
    if c5: C.append(f"C5 箇条書きが長い（50 字超）か、句点で終わる：{len(c5)} 枚（{'、'.join(map(str, c5))} 枚目）")
    for k, v in seen.items():
        if len(v) > 1: C.append(f"C2 同じ見出し：{'、'.join(map(str, v))} 枚目")
    print("\n### 3 候補")
    for c in C: print(c)
    if not C: print("なし")
    if layout:
        # 既存の検査は、このスクリプトと同じ skills/ の下の、隣のスキルから探す（git の有無、起動する場所に依らない）
        skills = Path(__file__).resolve().parent.parent
        cmd = ([str(skills / "pptx-build" / "check.py"), str(p), "--profile", profile] if p.suffix == ".pptx"
               else [str(skills / "slide-html" / "check.py"), str(p)])
        r = subprocess.run(["python3"] + cmd[:1] + cmd[1:], capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["（出力なし）"])[-1]
        print(f"\n### 4 既存の検査（{Path(cmd[0]).parent.name}、終了コード {r.returncode}）\n{last}")
    print(f"\n候補 {len(C)} 件")
    sys.exit(1 if C else 0)


if __name__ == "__main__":
    main()
