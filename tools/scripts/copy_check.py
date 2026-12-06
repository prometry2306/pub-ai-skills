#!/usr/bin/env python3
"""このリポジトリを、別のフォルダにコピーして、README の手順どおりに動くかを確かめる（コピー試験）。

使い方:
  python3 tools/scripts/copy_check.py              # 標準ライブラリだけで確認する
  python3 tools/scripts/copy_check.py --with-npm   # さらに、React 版と単体試験（npm install が要る）も動かす
  python3 tools/scripts/copy_check.py --keep       # 作業用のフォルダを残す（パスを表示する）

やること（元のフォルダは、読むだけで、書き換えない）:
  1. リポジトリを、一時フォルダにコピーする（node_modules、生成物は除く）
  2. 別の「プロジェクト」を作り、skills/ と agents/ を、.claude/ の下に置く（skills/README.md の手順）
  3. 通しの例（examples/support-desk/）に、各スキルの check.py を当てる
  4. 検索基盤（tools/knowledge-search）で、索引の作成、検索、評価を動かす
  5. スキルとエージェントの frontmatter、README の有無を確かめる
  6. md と html の相対リンク（リンク先のファイル、画像）が、コピーの中で切れていないか確かめる
終了コード: 0 すべて期待どおり / 1 期待と違うものがある
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
IGNORE = shutil.ignore_patterns("node_modules", "dist", ".DS_Store", "__pycache__", "test-results", "30_index", ".venv")
results = []


def record(name, ok, detail=""):
    results.append((name, ok))
    print(("OK  " if ok else "NG  ") + name + (("  ／ " + detail) if detail else ""))


def run(name, cmd, cwd, expect=(0,), must=None, timeout=300):
    """cmd を実行し、終了コードが expect に入るか、出力に must（正規表現）があるかを見る。"""
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        record(name, False, "実行できない：%s" % e)
        return ""
    out = (r.stdout + r.stderr).strip()
    last = out.splitlines()[-1] if out else "（出力なし）"
    ok = r.returncode in expect and (must is None or re.search(must, out) is not None)
    record(name, ok, "終了コード %d、%s" % (r.returncode, last[:90]))
    return out


def check_links(root):
    bad, n = [], 0
    for f in sorted(root.rglob("*")):
        if f.suffix not in (".md", ".html") or "node_modules" in f.parts:
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        for pat in (r"\]\(([^)\s]+)\)", r'(?:href|src)="([^"]+)"'):
            for m in re.finditer(pat, text):
                u = m.group(1)
                if re.match(r"(https?:|mailto:|#|data:|javascript:|tel:|/)", u):
                    continue  # 絶対パス（Vite の入口 /src/main.jsx など）は、対象にしない
                u = urllib.parse.unquote(u.split("#")[0].split("?")[0])
                if not u:
                    continue
                n += 1
                if not (f.parent / u).exists():
                    bad.append("%s → %s" % (f.relative_to(root), u))
    record("相対リンク（md、html、画像）：%d 本" % n, not bad, "切れ %d 本" % len(bad))
    for b in bad[:10]:
        print("      切れ：" + b)


def check_frontmatter(root):
    bad = []
    for d in sorted((root / "skills").iterdir()):
        if not d.is_dir():
            continue
        skill = d / "SKILL.md"
        if not (skill.exists() and (d / "README.md").exists() and re.match(r"---\nname: %s\n" % re.escape(d.name), skill.read_text(encoding="utf-8"))):
            bad.append("skills/" + d.name)
    for f in sorted((root / "agents").glob("*.md")):
        if f.name == "README.md":
            continue
        m = re.match(r"---\n(.*?)\n---\n", f.read_text(encoding="utf-8"), re.S)
        keys = set(re.findall(r"^([A-Za-z]+):", m.group(1), re.M)) if m else set()
        if not {"name", "description", "tools"} <= keys:
            bad.append("agents/" + f.name)
    record("スキルとエージェントの frontmatter、README", not bad, "不備：%s" % "、".join(bad) if bad else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--with-npm", action="store_true", help="React 版と単体試験も動かす（npm install が要る）")
    ap.add_argument("--keep", action="store_true", help="作業用のフォルダを残す")
    a = ap.parse_args()

    tmp = Path(tempfile.mkdtemp(prefix="copy_check_"))
    copy = tmp / "repo"
    proj = tmp / "proj"
    shutil.copytree(REPO, copy, ignore=IGNORE)
    (proj / ".claude").mkdir(parents=True)
    shutil.copytree(copy / "skills", proj / ".claude" / "skills")
    shutil.copytree(copy / "agents", proj / ".claude" / "agents")
    shutil.copytree(copy / "examples", proj / "examples")
    print("作業用フォルダ：%s\n" % tmp)

    py = sys.executable
    S = ".claude/skills/"
    E = "examples/support-desk/"
    print("## 1 スキルを別のプロジェクトに置いて、通しの例に当てる（期待：指摘 0 件）")
    run("requirements-elicitation", [py, "-I", S + "requirements-elicitation/check.py", E + "02_requests.md", E + "01_transcript.md"], proj, must="指摘 0 件")
    run("requirements-spec", [py, "-I", S + "requirements-spec/check.py", E + "03_requirements.md"], proj, must="指摘 0 件")
    run("mock-conventions", [py, "-I", S + "mock-conventions/check.py", E + "04_mock", "--all"], proj, must="指摘 0 件")
    run("react-conventions", [py, "-I", S + "react-conventions/check.py", E + "05_react"], proj, must="指摘 0 件")
    run("traceability-check（React 込み）", [py, "-I", S + "traceability-check/check.py", "--requests", E + "02_requests_approved.md",
        "--spec", E + "03_requirements_approved.md", "--mock", E + "04_mock", "--react", E + "05_react"], proj, must="指摘 0 件")
    run("slide-html", [py, "-I", S + "slide-html/check.py", E + "07_deck.html"], proj, must="指摘 0 件")
    run("deck-review（既存の検査も続けて実行。git の外でも動く）", [py, "-I", S + "deck-review/check.py", E + "07_deck.html", "--layout"], proj,
        must=r"既存の検査（slide-html、終了コード 0）")
    run("instruction-md-review", [py, "-I", S + "instruction-md-review/check.py", S + "slide-html/SKILL.md"], proj, must="指摘 0 件")
    run("safe-aws-operation（許可アカウント未指定は、使い方の誤り：2）", [py, "-I", S + "safe-aws-operation/check_account.py"],
        proj, expect=(2,), must="12 桁")

    print("\n## 2 検索基盤（標準ライブラリだけ）")
    ks = copy / "tools" / "knowledge-search"
    run("索引の作成（全文）", [py, "pipeline/build_index.py", "--rebuild"], ks, must="ファイル 7 / チャンク 28")
    run("検索", [py, "pipeline/search.py", "返送料 負担", "-k", "2"], ks, must="10_return_policy")
    run("評価（サンプル 12 問）", [py, "pipeline/eval_search.py", "-q", "40_eval/questions_sample.tsv"], ks, must="n=12")

    print("\n## 3 構成の点検")
    check_frontmatter(copy)
    check_links(copy)

    if a.with_npm:
        print("\n## 4 React 版と単体試験（npm）")
        react = proj / "examples" / "support-desk" / "05_react"
        auto = proj / "examples" / "support-desk" / "09_autotest"
        run("05_react：npm install", ["npm", "install", "--silent"], react, timeout=600)
        run("05_react：npm test", ["npm", "test"], react, must=r"pass 7")
        run("05_react：npm run build", ["npm", "run", "build"], react, must="built in")
        run("09_autotest：npm install", ["npm", "install", "--silent"], auto, timeout=600)
        run("09_autotest：npm test（vitest）", ["npm", "test"], auto, must=r"56 passed \| 5 expected fail")

    ng = [n for n, ok in results if not ok]
    print("\n結果：%d 件中、期待どおり %d、期待と違う %d" % (len(results), len(results) - len(ng), len(ng)))
    for n in ng:
        print("  期待と違う：" + n)
    if a.keep:
        print("作業用フォルダを残した：%s" % tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
