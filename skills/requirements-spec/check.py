#!/usr/bin/env python3
"""requirements-spec の機械チェック。要件 md が、要望に漏れなく紐づき、曖昧語を含まないかを測る。
使い方: check.py <要件.md> [<要望一覧.md>]
  要望一覧を渡すと、そこにある要望番号（R-001 の形）が、要件 md のどこかに出てくるかも確かめる。
終了コード: 0 = 指摘なし、1 = 指摘あり、2 = 実行できない"""
import re, sys, os

AMBIGUOUS = ["速く", "早く", "高速", "使いやすく", "使いやすい", "適切", "柔軟", "十分", "できるだけ",
             "なるべく", "快適", "簡単に", "スムーズ", "必要に応じて", "適宜", "いい感じ", "容易に", "ある程度"]
ID_ROW = re.compile(r"^\|\s*((?:FR|NFR)-\d{3})\s*\|")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def main():
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    path = sys.argv[1]
    if not os.path.isfile(path):
        print("ファイルがありません：" + path)
        return 2
    text = open(path, encoding="utf-8").read()
    issues = []
    ids, n_rows = {}, 0
    for no, line in enumerate(text.splitlines(), 1):
        m = ID_ROW.match(line)
        if not m:
            continue
        n_rows += 1
        rid = m.group(1)
        cs = cells(line)
        if rid in ids:
            issues.append(f"{no} 行目：{rid} が重複している（{ids[rid]} 行目にもある）")
        ids[rid] = no
        if len(cs) < 5:
            issues.append(f"{no} 行目：{rid} の列が足りない（ID、要件、根拠、受け入れ条件、状態の 5 列が要る）")
            continue
        req, basis, accept = cs[1], cs[2], cs[3]
        if not re.search(r"R-\d{3}", basis) and "提案" not in basis:
            issues.append(f"{no} 行目：{rid} の根拠に、要望番号（R-001 の形）も「提案」の印もない")
        if not accept or accept in ("-", "—", "なし"):
            issues.append(f"{no} 行目：{rid} の受け入れ条件が空")
        hit = [w for w in AMBIGUOUS if w in req or w in accept]
        if hit:
            issues.append(f"{no} 行目：{rid} に曖昧語がある（{'、'.join(hit)}）。数値か基準に直すか、「確認が要る点」へ移す")
    if n_rows == 0:
        issues.append("要件の行（| FR-001 | … または | NFR-001 | …）が 1 つもない")
    st = re.search(r"^[-*]?\s*状態[：:](.*)$", text, re.M)
    if not st:
        issues.append("「状態：」の行がない（未承認の案、と書く）")
    elif "承認済み" in st.group(1):
        issues.append("状態の行に「承認済み」とある。承認の記入は人の作業。書き手は「案（未承認）」と書く")
    if len(sys.argv) == 3:
        rp = sys.argv[2]
        if not os.path.isfile(rp):
            print("要望一覧がありません：" + rp)
            return 2
        req_ids = sorted(set(re.findall(r"R-\d{3}", open(rp, encoding="utf-8").read())))
        out_ids = set(re.findall(r"R-\d{3}", text))
        for r in req_ids:
            if r not in out_ids:
                issues.append(f"要望 {r} が、要件 md のどこにも出てこない（要件、確認が要る点、スコープ外のどれかに置く）")
        extra = sorted(out_ids - set(req_ids))
        for r in extra:
            issues.append(f"要件 md に {r} とあるが、要望一覧にない番号")
        print(f"要望 {len(req_ids)} 件、要件 {n_rows} 行")
    else:
        print(f"要件 {n_rows} 行（要望一覧は未指定）")
    for i in issues:
        print("  - " + i)
    print(f"指摘 {len(issues)} 件")
    return 1 if issues else 0


sys.exit(main())
