#!/usr/bin/env python3
"""react-conventions の機械チェック。
使い方: check.py <React 版のフォルダ> [--screens src/screens/X.jsx ...] [--baseline <元の package.json>] [--build]
  <React 版のフォルダ>  package.json と src/ があるフォルダ
  --screens             要件コメントを調べる画面。省略すると src/screens/*.jsx すべて
  --baseline            依存の比較の基準にする package.json。省略すると、git の HEAD と比べる（git 管理外なら、この検査は省く）
  --build               npx vite build も実行する（node_modules が要る）
終了コード: 0 指摘なし / 1 指摘あり / 2 使い方の誤り"""
import json, re, shutil, subprocess, sys
from pathlib import Path

# src の全ファイルに適用する禁止（コメントは除いて調べる）
FORBID = [(r"\bfetch\s*\(", "fetch の直接の呼び出し（src/api.js の窓口を使う）"),
          (r"XMLHttpRequest", "XMLHttpRequest（src/api.js の窓口を使う）"),
          (r"\bnavigator\.sendBeacon\b|\bnew\s+WebSocket\b|\bnew\s+EventSource\b", "窓口を通らない通信（src/api.js に置く）"),
          (r"dangerouslySetInnerHTML", "dangerouslySetInnerHTML"),
          (r"\beval\s*\(", "eval("),
          (r"\blocalStorage\b|\bsessionStorage\b|\bindexedDB\b", "ブラウザへの保存（個人情報を保存しない）")]
API = "src/api.js"            # 窓口。ここだけは、通信の禁止の対象外
API_ONLY = {FORBID[0][0], FORBID[1][0], FORBID[2][0]}
REQ = re.compile(r"(?:FR|NFR)-\d+|なし（提案）")

def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"(^|\s)//.*$", r"\1", t, flags=re.M)

def deps(pj):
    return {**pj.get("dependencies", {}), **pj.get("devDependencies", {})}

def baseline_deps(root, baseline):
    """基準の依存を返す。(依存の辞書, None) か、(None, 省略の理由)"""
    if baseline:
        p = Path(baseline)
        if not p.is_file():
            return None, f"--baseline のファイルがない：{baseline}"
        return deps(json.loads(p.read_text(encoding="utf-8"))), None
    if not shutil.which("git"):
        return None, "git がない"
    if run(["git", "ls-files", "--error-unmatch", "package.json"], root).returncode:
        return None, "git 管理外（package.json が追跡されていない）"
    r = run(["git", "show", "HEAD:./package.json"], root)
    if r.returncode:
        return None, "git の HEAD に package.json がない"
    return deps(json.loads(r.stdout)), None

def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__); return 2
    root = Path(argv[0]).resolve()
    if not (root / "package.json").is_file() or not (root / "src").is_dir():
        print(f"{root} に package.json か src/ がない"); return 2
    rest, screens, baseline, build, i = argv[1:], [], None, False, 0
    while i < len(rest):
        a = rest[i]
        if a == "--build":
            build = True
        elif a == "--baseline" and i + 1 < len(rest):
            baseline = rest[i + 1]; i += 1
        elif a == "--screens":
            while i + 1 < len(rest) and not rest[i + 1].startswith("--"):
                screens.append(rest[i + 1]); i += 1
        else:
            print(f"知らない引数：{a}"); print(__doc__); return 2
        i += 1
    issues, notes = [], []
    src = root / "src"
    files = [p for p in sorted(src.rglob("*")) if p.suffix in (".js", ".jsx", ".mjs") and not p.name.endswith(".test.mjs")]
    if not (root / API).is_file():
        issues.append(f"{API}：API の窓口がない")
    for p in files:
        rel = p.relative_to(root).as_posix()
        t = strip_comments(p.read_text(encoding="utf-8"))
        for pat, name in FORBID:
            if rel == API and pat in API_ONLY:
                continue
            if re.search(pat, t):
                issues.append(f"{rel}：使えない：{name}")
    # 要件コメント
    if not screens:
        screens = [p.relative_to(root).as_posix() for p in sorted((src / "screens").glob("*.jsx"))] if (src / "screens").is_dir() else []
    for s in screens:
        p = root / s
        if not p.is_file():
            issues.append(f"{s}：指定の画面がない"); continue
        head = "\n".join(p.read_text(encoding="utf-8").splitlines()[:20])
        m = re.search(r"^\s*//\s*要件[：:](.*)$", head, flags=re.M)
        if not m:
            issues.append(f"{s}：先頭 20 行以内に「// 要件：FR-001」のコメントがない")
        elif not REQ.search(m.group(1)):
            issues.append(f"{s}：要件のコメントに、FR-xxx / NFR-xxx も「なし（提案）」もない")
    # 純粋な関数（export function を持つ src/*.js。窓口を除く）には、同名のテストがある
    for p in sorted(src.glob("*.js")):
        rel = p.relative_to(root).as_posix()
        if rel != API and re.search(r"^export\s+function\b", p.read_text(encoding="utf-8"), flags=re.M):
            if not (src / f"{p.stem}.test.mjs").is_file():
                issues.append(f"{rel}：関数があるのに、src/{p.stem}.test.mjs がない")
    # 依存
    base, why = baseline_deps(root, baseline)
    if base is None:
        notes.append(f"依存の変更の検査は省略（{why}）")
    else:
        now = deps(json.loads((root / "package.json").read_text(encoding="utf-8")))
        for k in sorted(set(now) - set(base)):
            issues.append(f"package.json：依存が足されている：{k}")
        for k in sorted(set(base) - set(now)):
            issues.append(f"package.json：依存が消えている：{k}")
        for k in sorted(k for k in set(now) & set(base) if now[k] != base[k]):
            issues.append(f"package.json：依存の版が変わっている：{k}（{base[k]} → {now[k]}）")
    # テスト
    tests = sorted(src.glob("*.test.mjs"))
    if not shutil.which("node"):
        notes.append("node がないため、node --test は省略")
    elif tests:
        r = run(["node", "--test"] + [str(t) for t in tests], root)
        if r.returncode:
            issues.append("node --test が失敗した")
    else:
        notes.append("src/*.test.mjs がないため、node --test は省略")
    if build:
        if not (root / "node_modules").is_dir():
            issues.append("--build：node_modules がない（ビルドを確かめられない）")
        else:
            r = run(["npx", "vite", "build"], root)
            if r.returncode:
                tail = (r.stderr or r.stdout).strip().splitlines()[-1:]
                issues.append("vite build が失敗した：" + (tail[0] if tail else ""))
    print(f"src の js・jsx {len(files)} 本、画面 {len(screens)} 本、テスト {len(tests)} 本" + ("、ビルドあり" if build else "、ビルドなし"))
    for n in notes:
        print("  - 注：" + n)
    for x in issues:
        print("  - " + x)
    print(f"指摘 {len(issues)} 件")
    return 1 if issues else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
