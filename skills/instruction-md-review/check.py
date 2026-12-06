#!/usr/bin/env python3
"""指示用の md（CLAUDE.md、AGENTS.md、SKILL.md、エージェントの md）を、機械で測る。読み取りのみ。

使い方: check.py <md> [<md> ...] [--max-lines N]

指摘（E。終了コード 1）:
  E1 認証情報らしい文字列（キー、トークン、パスワードの値）
  E2 リンク先のファイルがない（相対リンク）
  E3 frontmatter の不備（SKILL.md の name がフォルダ名と違う、description がない、エージェントの description がない）
  E4 取り消せない操作（削除、送信、公開、push、デプロイなど）が出てくるのに、「承認」「確認」の語が、ファイルのどこにもない
報告（W。削る・具体化する候補。判定は人が行う）:
  W1 行数が目安を超える（既定 200 行。--max-lines で変える）。@参照を含めた実効の大きさも出す
  W2 曖昧な語（適切に、適宜、必要に応じて、しっかり、など）がある行
  W3 重複する行（正規化して 15 字以上が、2 回以上）
  W4 再試行・繰り返しに、上限の語（最大、回まで）がない
  W5 「禁止／やってはいけない」「出力」の節が見当たらない
終了コード: 0 = 指摘なし、1 = 指摘あり、2 = 実行できない
"""
import argparse, re, sys, unicodedata
from pathlib import Path

VAGUE = ["適切に", "適宜", "必要に応じて", "しっかり", "丁寧に", "なるべく", "できるだけ", "うまく", "いい感じ", "柔軟に", "十分に", "注意すること", "気をつけ"]
IRREV = ["削除", "送信", "公開", "push", "デプロイ", "deploy", "force", "drop table", "rm -rf", "上書き"]
SECRET = [r"AKIA[0-9A-Z]{12,}", r"(?i)(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*['\"]?[A-Za-z0-9/+_\-]{12,}", r"sk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{20,}"]


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"[\s\-*>`|#・、。,.:：;；()（）「」\[\]]+", "", s)


def review(path, max_lines):
    p = Path(path)
    if not p.exists():
        print(f"見つかりません: {path}"); sys.exit(2)
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    E, W = [], []

    # frontmatter
    fm = None
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end:
            fm = "\n".join(lines[1:end])
    if p.name == "SKILL.md":
        if not fm: E.append("E3 frontmatter がない")
        else:
            n = re.search(r"^name:\s*(\S+)", fm, re.M)
            if not n or n.group(1) != p.parent.name: E.append(f"E3 name がフォルダ名（{p.parent.name}）と違う、またはない")
            if not re.search(r"^description:\s*\S", fm, re.M): E.append("E3 description がない")
            elif not re.search(r"使う|使用|呼ぶ|とき", fm): W.append("W5 description に、「いつ使うか」が見当たらない")
    elif fm and "tools" in fm and not re.search(r"^description:\s*\S", fm, re.M):
        E.append("E3 エージェントの description がない")

    # 認証情報
    in_code = False
    for i, l in enumerate(lines, 1):
        for pat in SECRET:
            if re.search(pat, l):
                E.append(f"E1 {i} 行：認証情報らしい文字列（値は出さない）"); break

    # リンク
    for i, l in enumerate(lines, 1):
        for m in re.finditer(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", l):
            t = m.group(1)
            if re.match(r"^[a-z]+:", t) or t.startswith("/"): continue
            if not (p.parent / t).exists():
                E.append(f"E2 {i} 行：リンク先がない {t}")

    # 取り消せない操作
    body = text.lower()
    hits = [w for w in IRREV if w.lower() in body]
    if hits and not re.search(r"承認|確認|許可", text):
        E.append(f"E4 取り消せない操作（{'、'.join(hits)}）が出てくるが、「承認」「確認」の語がない")

    # 大きさ（@参照を含める）
    eff = len(text)
    for m in re.finditer(r"^@(\S+)\s*$", text, re.M):
        q = (p.parent / m.group(1))
        if q.exists(): eff += len(q.read_text(encoding="utf-8", errors="replace"))
    if len(lines) > max_lines or eff > 3 * len(text) and eff > 8000:
        W.append(f"W1 {len(lines)} 行、{len(text)} 字（@参照を含めた実効 {eff} 字）。目安 {max_lines} 行")
    info = f"{len(lines)} 行、{len(text)} 字、実効 {eff} 字"

    # 曖昧語
    for i, l in enumerate(lines, 1):
        v = [w for w in VAGUE if w in l]
        if v: W.append(f"W2 {i} 行：曖昧な語「{'、'.join(v)}」")

    # 重複
    seen = {}
    for i, l in enumerate(lines, 1):
        if l.lstrip().startswith(("```", "|---", "---")): continue
        k = norm(l)
        if len(k) >= 15: seen.setdefault(k, []).append(i)
    for k, v in seen.items():
        if len(v) > 1: W.append(f"W3 重複：{'、'.join(map(str, v))} 行")

    # 再試行
    for i, l in enumerate(lines, 1):
        if re.search(r"再試行|リトライ|繰り返", l) and not re.search(r"最大|回まで|上限|回以内|\d回", l):
            W.append(f"W4 {i} 行：再試行・繰り返しに上限の語がない")

    # 節
    if not re.search(r"禁止|やってはいけない|してはいけない|やらない", text): W.append("W5 「禁止／やってはいけない」の記述が見当たらない")
    if not re.search(r"出力|返す形|返答", text): W.append("W5 「出力」の記述が見当たらない")
    return info, E, W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--max-lines", type=int, default=200)
    a = ap.parse_args()
    te = tw = 0
    for f in a.files:
        info, E, W = review(f, a.max_lines)
        print(f"== {f}（{info}）")
        for m in E: print("  " + m)
        for m in W: print("  " + m)
        te += len(E); tw += len(W)
    print(f"指摘 {te} 件、候補・報告 {tw} 件")
    sys.exit(1 if te else 0)


if __name__ == "__main__":
    main()
