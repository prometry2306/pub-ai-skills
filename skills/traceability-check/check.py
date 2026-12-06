#!/usr/bin/env python3
"""要望 → 要件 → モック → React の追跡を、横断して測る（読み取りのみ。何も書き換えない）。

使い方:
  check.py --requests <要望一覧.md> --spec <要件.md> [--spec <非機能.md> ...]
           [--mock <画面のhtmlか、フォルダ> ...] [--react <フォルダかファイル> ...] [--strict] [--matrix]

測るもの（エラー = 指摘。終了コード 1）:
  E1 要望一覧の R-xxx が、要件の根拠にも、変換表にも出てこない（要望が消えている）
  E2 要件の根拠にある R-xxx が、要望一覧にない（根拠が架空）
  E3 モック・React が記録した FR/NFR-xxx が、要件にない（孤立）
  E4 要件の状態が「承認済み」でないのに、モック・React が記録している（承認前の実装）
  E5 モック・React に、要件の記録（`要件：`）がない画面・ファイル（--mock/--react で指したもの）
報告のみ（--strict で、エラー扱い）:
  W1 要件が、モックにも React にも記録されていない（未着手）
  W2 React にあるが、モックにない要件（モックを経ていない）
  W3 「なし（提案）」の画面・ファイル（提案の一覧）
終了コード: 0 = エラーなし、1 = エラーあり、2 = 実行できない
"""
import argparse, re, sys
from pathlib import Path

ID = r"N?FR-\d{3}"
req_row = re.compile(r"^\|\s*(R-\d{3})\s*\|(.*)$", re.M)
spec_row = re.compile(r"^\|\s*(" + ID + r")\s*\|(.*)$", re.M)


def read(p):
    return Path(p).read_text(encoding="utf-8", errors="replace")


def files(paths, exts):
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            # 依存、生成物、設定ファイル（vite.config.js など）は、要件の記録を持たないので数えない
            out += [f for f in sorted(p.rglob("*")) if f.suffix in exts and not ({"node_modules", ".git", "dist"} & set(f.parts)) and ".config." not in f.name]
        elif p.exists():
            out.append(p)
        else:
            print(f"見つかりません: {p}"); sys.exit(2)
    return out


def mock_refs(f):
    t = read(f)
    m = re.search(r"<!--\s*要件[：:]\s*(.*?)-->", t, re.S)
    return None if not m else m.group(1)


def react_refs(f):
    for line in read(f).splitlines()[:20]:
        m = re.match(r"\s*//\s*要件[：:]\s*(.*)$", line)
        if m: return m.group(1)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", required=True)
    ap.add_argument("--spec", action="append", required=True)
    ap.add_argument("--mock", action="append", default=[])
    ap.add_argument("--react", action="append", default=[])
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--matrix", action="store_true")
    a = ap.parse_args()

    requests = {m.group(1) for m in req_row.finditer(read(a.requests))}
    if not requests:
        print("要望一覧に R-xxx の行がありません"); sys.exit(2)
    specs, spec_text = {}, ""
    for s in a.spec:
        t = read(s); spec_text += t + "\n"
        status = re.search(r"状態[：:]\s*(\S+)", t)
        approved = bool(status and "承認済み" in status.group(1))
        for m in spec_row.finditer(t):
            cells = [c.strip() for c in m.group(2).split("|")]
            specs[m.group(1)] = {"basis": cells[1] if len(cells) > 1 else "", "file": s, "approved": approved}
    if not specs:
        print("要件に FR-xxx の行がありません"); sys.exit(2)
    table_rows = {m.group(1) for m in req_row.finditer(spec_text)}

    E, W = [], []
    basis_reqs = set()
    for i, d in specs.items():
        rs = set(re.findall(r"R-\d{3}", d["basis"]))
        d["reqs"] = rs
        basis_reqs |= rs
        for r in sorted(rs - requests):
            E.append(f"E2 {i} の根拠 {r} が、要望一覧にない")
    for r in sorted(requests - basis_reqs - table_rows):
        E.append(f"E1 要望 {r} が、要件の根拠にも変換表にも出てこない")

    refs = {}  # id -> {"mock": [..], "react": [..]}
    proposals = []
    def take(kind, f, text):
        if text is None:
            E.append(f"E5 {f}：要件の記録（`要件：`）がない"); return
        ids = re.findall(ID, text)
        if not ids:
            if "提案" in text: proposals.append(f"{kind} {f}")
            else: E.append(f"E5 {f}：要件の記録に、FR/NFR の番号も「なし（提案）」もない")
            return
        for i in ids:
            refs.setdefault(i, {"mock": [], "react": []})[kind].append(f.name)
            if i not in specs:
                E.append(f"E3 {f.name} が記録した {i} が、要件にない")
            elif not specs[i]["approved"]:
                E.append(f"E4 {f.name} が記録した {i} は、承認済みでない要件（{Path(specs[i]['file']).name}）")
    for f in files(a.mock, {".html"}):
        take("mock", f, mock_refs(f))
    for f in files(a.react, {".js", ".jsx", ".ts", ".tsx"}):
        if f.name.endswith((".test.js", ".test.jsx", ".test.ts", ".test.tsx", ".d.ts")): continue
        take("react", f, react_refs(f))

    for i in specs:
        r = refs.get(i, {"mock": [], "react": []})
        if not r["mock"] and not r["react"]:
            if a.mock or a.react: W.append(f"W1 {i} は、モックにも React にも記録がない")
        elif r["react"] and not r["mock"] and a.mock:
            W.append(f"W2 {i} は React にあるが、モックにない")
    for p in proposals:
        W.append(f"W3 提案：{p}")

    if a.matrix:
        print("| 要件 | 根拠 | 状態 | モック | React |\n|---|---|---|---|---|")
        for i, d in sorted(specs.items()):
            r = refs.get(i, {"mock": [], "react": []})
            print(f"| {i} | {'、'.join(sorted(d['reqs'])) or d['basis']} | {'承認済み' if d['approved'] else '未承認'} | {'、'.join(r['mock']) or '—'} | {'、'.join(r['react']) or '—'} |")
        print()
    for m in E: print(m)
    for m in W: print(("エラー扱い " if a.strict else "") + m)
    bad = len(E) + (len(W) if a.strict else 0)
    print(f"要望 {len(requests)} 件、要件 {len(specs)} 件、モック {sum(len(v['mock']) for v in refs.values())} 件の記録、React {sum(len(v['react']) for v in refs.values())} 件の記録。指摘 {len(E)} 件、報告 {len(W)} 件")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
