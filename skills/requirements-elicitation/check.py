#!/usr/bin/env python3
"""requirements-elicitation の機械チェック。要望一覧が、文字起こしの原文に裏づけられているかを測る。
使い方: check.py <要望一覧.md> <文字起こし.md> [補助の資料 ...]
  要望の行（| R-001 | 領域 | 課題・要望 | 原文の引用 | 出た意見・案 |）ごとに、次を確かめる。
  ・ID の重複、欠番
  ・原文の引用が、文字起こしにあるか（空白と句読点を除いて照合）。10 字以上あるか
  ・課題・要望の中の数値が、文字起こし（か補助の資料）にあるか
  ・決定を意味する語（決定、合意、承認、確定）が、課題・要望にないか
  ・「状態：」の行があり、「承認済み」でないか
終了コード: 0 = 指摘なし、1 = 指摘あり、2 = 実行できない"""
import os, re, sys, unicodedata

ROW = re.compile(r"^\|\s*(R-\d{3})\s*\|")
DECISION = ["決定", "合意", "承認", "確定"]
PUNCT = re.compile(r"[\s、。，．,.・「」『』（）()\[\]【】！？!?～〜…：:；;\"'`*_\-ー—–]+")


def norm(s):
    return PUNCT.sub("", unicodedata.normalize("NFKC", s))


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read(p):
    return open(p, encoding="utf-8").read()


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    path, tpath, aux = sys.argv[1], sys.argv[2], sys.argv[3:]
    for p in [path, tpath] + aux:
        if not os.path.isfile(p):
            print("ファイルがありません：" + p)
            return 2
    text = read(path)
    src_norm = norm(read(tpath))
    src_digits = set(re.findall(r"\d+(?:\.\d+)?", unicodedata.normalize("NFKC", read(tpath) + "".join(read(a) for a in aux))))
    issues, ids, n = [], {}, 0
    for no, line in enumerate(text.splitlines(), 1):
        m = ROW.match(line)
        if not m:
            continue
        n += 1
        rid = m.group(1)
        cs = cells(line)
        if rid in ids:
            issues.append(f"{no} 行目：{rid} が重複している（{ids[rid]} 行目にもある）")
        ids[rid] = no
        if len(cs) < 5:
            issues.append(f"{no} 行目：{rid} の列が足りない（ID、領域、課題・要望、原文の引用、出た意見・案の 5 列が要る）")
            continue
        req, quote = cs[2], cs[3]
        if not quote or quote in ("-", "—", "なし"):
            issues.append(f"{no} 行目：{rid} に原文の引用がない")
        else:
            for q in re.split(r"[／/]", quote):
                q = q.strip()
                if not q:
                    continue
                nq = norm(q)
                if len(nq) < 10:
                    issues.append(f"{no} 行目：{rid} の引用が短い（{len(nq)} 字。10 字以上）：{q[:20]}")
                elif nq not in src_norm:
                    issues.append(f"{no} 行目：{rid} の引用が原文にない（直した、または作った可能性）：{q[:24]}")
        for d in DECISION:
            if d in req:
                issues.append(f"{no} 行目：{rid} の課題・要望に「{d}」とある。どれを対応するかは、人が決める")
                break
        miss = sorted({x for x in re.findall(r"\d+(?:\.\d+)?", unicodedata.normalize("NFKC", req)) if x not in src_digits})
        if miss:
            issues.append(f"{no} 行目：{rid} の課題・要望の数値が、原文にない（{'、'.join(miss)}）")
    if n == 0:
        issues.append("要望の行（| R-001 | … ）が 1 つもない")
    else:
        nums = sorted(int(i[2:]) for i in ids)
        gap = [i for i in range(1, nums[-1] + 1) if i not in nums]
        if gap:
            issues.append("ID に欠番がある：" + "、".join(f"R-{i:03d}" for i in gap[:10]))
    st = re.search(r"^[-*]?\s*状態[：:](.*)$", text, re.M)
    if not st:
        issues.append("「状態：」の行がない（案（未承認）と書く）")
    elif "承認済み" in st.group(1):
        issues.append("状態の行に「承認済み」とある。承認の記入は人の作業。書き手は「案（未承認）」と書く")
    for i in issues:
        print("- " + i)
    print(f"要望 {n} 件、指摘 {len(issues)} 件")
    return 1 if issues else 0


sys.exit(main())
