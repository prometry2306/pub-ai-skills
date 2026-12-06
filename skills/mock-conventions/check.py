#!/usr/bin/env python3
"""mock-conventions の機械チェック（素の html + css + js の操作モック用）。

使い方:
  check.py <モックのフォルダ> [--all | --screens <html> ...] [--exclude <glob> ...]

  <モックのフォルダ>  html、css、js を含むフォルダ。配下を再帰して探す（構成は問わない）
  --all               全 html に、要件番号のコメントを求める
  --screens <html>... 指した html（フォルダからの相対）だけに、要件番号のコメントを求める
  --exclude <glob>    検査から外す（フォルダからの相対。例：js/vendor/*  js/generated_*.js）。繰り返し可

測るもの:
  - html の <script src>、<link href>、<a href> の読み込み先が実在する
  - css、js の ?v= の版が、全 html で 1 種類
  - 要件番号のコメント <!-- 要件：FR-001 --> の有無（--all か --screens の対象）
  - js と html 内の <script> に、fetch( と XMLHttpRequest がない
  - node があれば js の構文

終了コード: 0 指摘なし / 1 指摘あり / 2 使い方の誤り"""
import fnmatch, re, shutil, subprocess, sys
from pathlib import Path

REQ = re.compile(r"<!--\s*要件[：:]([^>]*?)-->")
REQ_OK = re.compile(r"(?:FR|NFR)-\d+|なし（提案）")
FORBIDDEN = (r"\bfetch\s*\(", r"XMLHttpRequest")
SKIP_SCHEMES = ("http://", "https://", "//", "mailto:", "tel:", "data:", "javascript:")


def parse(argv):
    root, mode, screens, excl = None, None, [], []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--all":
            mode = "all"
        elif a in ("--screens", "--exclude"):
            i += 1
            vals = []
            while i < len(argv) and not argv[i].startswith("--"):
                vals.append(argv[i]); i += 1
            if not vals:
                return None
            (screens if a == "--screens" else excl).extend(vals)
            continue
        elif a.startswith("-"):
            return None
        elif root is None:
            root = a
        else:
            return None
        i += 1
    if root is None or (mode == "all" and screens):
        return None
    return Path(root), ("all" if mode == "all" else "screens"), screens, excl


def main(argv):
    p = parse(argv)
    if p is None:
        print(__doc__); return 2
    root, mode, screens, excl = p
    if not root.is_dir():
        print(f"{root} はフォルダではない"); return 2

    def skipped(f):
        rel = f.relative_to(root).as_posix()
        return any(fnmatch.fnmatch(rel, g) for g in excl)

    htmls = [h for h in sorted(root.rglob("*.html")) if not skipped(h)]
    if not htmls:
        print(f"{root} に html がない"); return 2
    issues, versions, unversioned = [], {}, []
    for h in htmls:
        rel = h.relative_to(root).as_posix()
        t = h.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:src|href)="([^"#]*?)(\?v=([^"#]*))?(?:#[^"]*)?"', t):
            ref = m.group(1)
            if not ref or ref.startswith(SKIP_SCHEMES):
                continue
            if not (h.parent / ref).exists():
                issues.append(f"{rel}：読み込み先がない：{ref}")
            if ref.endswith((".css", ".js")):
                if m.group(3):
                    versions.setdefault(m.group(3), []).append(rel)
                else:
                    unversioned.append(f"{rel}：{ref}")
        for s in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", t, re.S):
            for pat in FORBIDDEN:
                if re.search(pat, s):
                    issues.append(f"{rel}：html 内の script に、file:// で動かない記述：{pat}")
    if len(versions) > 1:
        issues.append("?v= の版が、html の間で揃っていない：" + "、".join(
            f"{v}（{len(set(fs))} 枚）" for v, fs in sorted(versions.items())))

    if versions:
        for u in unversioned:
            issues.append(f"他の html は ?v= を使っているが、この読み込みにない：{u}")

    if mode == "all":
        targets = [h.relative_to(root).as_posix() for h in htmls]
    else:
        targets = screens
    for s in targets:
        f = root / s
        if not f.is_file():
            issues.append(f"{s}：指定の html がない"); continue
        m = REQ.search(f.read_text(encoding="utf-8"))
        if not m:
            issues.append(f"{s}：要件番号のコメント（<!-- 要件：FR-001 -->）がない")
        elif not REQ_OK.search(m.group(1)):
            issues.append(f"{s}：要件のコメントに、FR-xxx / NFR-xxx も「なし（提案）」もない")

    js = [j for j in sorted(root.rglob("*.js")) if not skipped(j)]
    for j in js:
        rel = j.relative_to(root).as_posix()
        t = j.read_text(encoding="utf-8")
        for pat in FORBIDDEN:
            if re.search(pat, t):
                issues.append(f"{rel}：file:// で動かないため使えない：{pat}")
    node = shutil.which("node")
    if node:
        for j in js:
            r = subprocess.run([node, "--check", str(j)], capture_output=True, text=True)
            if r.returncode:
                first = r.stderr.strip().splitlines()[0] if r.stderr.strip() else ""
                issues.append(f"{j.relative_to(root).as_posix()}：構文エラー：{first}")
    print(f"html {len(htmls)} 枚、js {len(js)} 本、要件コメントの検査 {len(targets)} 枚"
          + ("" if node else "（node なし：js の構文は未確認）"))
    for i in issues:
        print("  - " + i)
    print(f"指摘 {len(issues)} 件")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
