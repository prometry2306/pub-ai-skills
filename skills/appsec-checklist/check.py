#!/usr/bin/env python3
"""appsec-checklist の検査（読み取りのみ。標準ライブラリだけ）。

使い方:
  check.py scan <コードのフォルダ または ファイル>   危険なコードの「候補」を、観点の ID つきで出す
  check.py report <指摘の表.md>                       指摘の書式（年版つきの ID、根拠、見た範囲、秘密の混入）を測る

scan が拾うのは、機械で見つけやすい一部だけ。候補は指摘ではない（誤検知がある）。
終了コード: 0 問題なし（scan は常に 0） / 1 指摘あり（report） / 2 使い方の誤り"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(HERE, "catalog.md")

CODE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rb", ".php", ".cs", ".kt", ".sh", ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".conf"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "target"}
SKIP_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock"}
MAX_BYTES = 1_000_000

# (ID, 名前, 正規表現, 値を隠すか)
RULES = [
    ("A05:2025", "shell=True のコマンド実行", r"subprocess\.\w+\(.*shell\s*=\s*True", False),
    ("A05:2025", "os.system", r"\bos\.system\(", False),
    ("A05:2025", "eval / exec", r"(?<![\w.])(eval|exec)\(", False),
    ("A05:2025", "SQL を文字列の組み立てで実行", r"\.(execute|executemany|raw)\(\s*(f[\"']|[\"'][^\"']*[\"']\s*(%|\+)|.*\.format\()", False),
    ("A05:2025", "HTML への直接の挿入", r"(\.innerHTML\s*=|dangerouslySetInnerHTML|document\.write\()", False),
    ("A08:2025", "信頼できないデータの復元（pickle、marshal）", r"\b(pickle|cPickle|marshal)\.loads?\(", False),
    ("A08:2025", "yaml.load（Loader 指定なし）", r"yaml\.load\((?!.*Loader\s*=\s*(yaml\.)?SafeLoader)", False),
    ("A04:2025", "弱いハッシュ（md5、sha1）", r"hashlib\.(md5|sha1)\(", False),
    ("A04:2025", "証明書の検証を無効化", r"(verify\s*=\s*False|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true)", False),
    ("A04:2025", "コードに書かれた秘密らしい値", r"(?i)(password|passwd|secret|api[_-]?key|access[_-]?key|token)\w*\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']", True),
    ("A04:2025", "キーの形式の文字列", r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----)", True),
    ("A02:2025", "デバッグの有効化", r"(?i)\bdebug\s*=\s*True\b", False),
    ("A02:2025", "CORS の全許可", r"(allow_origins\s*=\s*\[\s*[\"']\*[\"']|Access-Control-Allow-Origin[\"']?\s*[:,]\s*[\"']?\*)", False),
    ("A02:2025", "全インターフェースでの待ち受け", r"host\s*=\s*[\"']0\.0\.0\.0[\"']", False),
    ("A07:2025", "JWT の署名検証の無効化", r"(verify_signature[\"']?\s*:\s*False|jwt\.decode\(.*verify\s*=\s*False|algorithms\s*=\s*\[?[\"']none[\"'])", False),
    ("A10:2025", "例外の握りつぶし", r"except\b[^:\n]*:\s*pass\b", False),
    ("A01:2025", "利用者の入力から作った URL を取得（SSRF の候補。API7:2023 も確認）", r"(requests|httpx|urllib\.request)\.\w+\(.*(request\.|params\[|args\.get|\.json\(\)|input\()", False),
    ("LLM10:2026", "モデルの出力の実行（eval、exec、shell へ渡す）", r"(eval|exec|os\.system|subprocess\.\w+)\(.*(response|completion|llm|output|answer)", False),
]
COMPILED = [(i, n, re.compile(p), m) for i, n, p, m in RULES]


def iter_files(target):
    if os.path.isfile(target):
        yield target
        return
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in sorted(files):
            if f in SKIP_NAMES:
                continue
            ext = os.path.splitext(f)[1].lower()
            if ext in CODE_EXT or f == "Dockerfile":
                yield os.path.join(root, f)


def mask(line, rx):
    m = rx.search(line)
    if not m:
        return line.strip()[:120]
    s = line.strip()
    return re.sub(r"([\"'])[^\"'\s]{8,}([\"'])", r"\1<値は出さない>\2", s)[:120]


def scan(target):
    if not os.path.exists(target):
        print("対象が見つからない:", target); return 2
    hits = []
    files = 0
    for path in iter_files(target):
        try:
            if os.path.getsize(path) > MAX_BYTES:
                continue
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        files += 1
        for no, line in enumerate(text.splitlines(), 1):
            for cid, name, rx, hide in COMPILED:
                if rx.search(line):
                    shown = mask(line, rx) if hide else line.strip()[:120]
                    hits.append((path, no, cid, name, shown))
    print(f"走査したファイル：{files} 件。候補：{len(hits)} 件（候補は指摘ではない。読んで確かめること）")
    print("拾えるのは一部（観点のうち、機械で見つけやすいもの）。認可、業務の流れ、LLM の権限の設計などは、拾えない。")
    if hits:
        print("\n| 位置 | ID | 候補 | 該当行 |\n|---|---|---|---|")
        for path, no, cid, name, shown in hits:
            print(f"| {path}:{no} | {cid} | {name} | `{shown.replace('|', '/')}` |")
    return 0


def load_ids():
    text = open(CATALOG, encoding="utf-8").read()
    ids = set(re.findall(r"\|\s*((?:A\d\d:2025|API\d+:2023|LLM\d\d:20\d\d|ASI\d\d))\s*\|", text))
    chapters = set(re.findall(r"\|\s*(V\d+)\s*\|", text))
    return ids, chapters


BARE = re.compile(r"(?<![\w:])(A\d\d|API\d{1,2}|LLM\d\d)(?![\w:])")
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|(?i:password|secret|token)\s*[:=]\s*\S{8,})")
JUDGMENTS = {"指摘", "要確認", "問題なし（この範囲）", "対象外", "未確認"}
LEVELS = {"高", "中", "低"}


def table_rows(lines, start_pat):
    """見出しの後ろの最初の表の行（セルの配列）を返す"""
    out, on = [], False
    for ln in lines:
        if re.match(start_pat, ln):
            on = True
            continue
        if on:
            if ln.startswith("## "):
                break
            if ln.startswith("|"):
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                if cells and not all(re.fullmatch(r"-+", c) for c in cells):
                    out.append(cells)
    return out[1:] if out else []  # 先頭は見出し行


def report(path):
    if not os.path.isfile(path):
        print("ファイルが見つからない:", path); return 2
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    ids, chapters = load_ids()
    errs = []

    for label in ("対象と範囲", "使った一覧", "見ていない範囲", "版の確認日"):
        if not re.search(r"^-\s*" + label + r"[：:]\s*\S", text, re.M):
            errs.append(f"冒頭の「{label}」が、書かれていない")

    findings = table_rows(lines, r"^## 指摘")
    judge = table_rows(lines, r"^## 観点ごとの判定")
    if not findings and not judge:
        errs.append("「指摘」「観点ごとの判定」の表が見つからない")

    for r in findings:
        if len(r) < 8:
            errs.append(f"指摘 {r[0] if r else '?'}：列が足りない（# ID 判定 深刻度 確かさ 根拠 内容 参照）"); continue
        n, cid, j, sev, conf, ev, body = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        if cid not in ids:
            errs.append(f"指摘 {n}：ID「{cid}」が、catalog.md にない（年版つきで書く）")
        if j not in JUDGMENTS:
            errs.append(f"指摘 {n}：判定「{j}」が、決まった語（{'、'.join(sorted(JUDGMENTS))}）でない")
        if j == "指摘":
            if sev not in LEVELS or conf not in LEVELS:
                errs.append(f"指摘 {n}：深刻度、確かさは、高・中・低のどれか")
            if not re.search(r"\S+:\d+", ev):
                errs.append(f"指摘 {n}：根拠に、ファイルと行（例 app/db.py:42）がない")
            if conf == "低" and re.search(r"(である|確実|間違いなく)", body):
                errs.append(f"指摘 {n}：確かさが低いのに、断定している")

    for r in judge:
        if len(r) < 3:
            errs.append("観点ごとの判定：列が足りない（ID 判定 見た範囲、理由）"); continue
        cid, j, rng = r[0], r[1], r[2]
        if cid not in ids and cid not in chapters:
            errs.append(f"観点ごとの判定：ID「{cid}」が、catalog.md にない")
        if j not in JUDGMENTS:
            errs.append(f"観点ごとの判定 {cid}：判定「{j}」が、決まった語でない")
        if j in ("問題なし（この範囲）", "対象外", "未確認") and not rng:
            errs.append(f"観点ごとの判定 {cid}：「{j}」に、見た範囲か理由がない")

    for no, ln in enumerate(lines, 1):
        if SECRET.search(ln):
            errs.append(f"{no} 行：秘密らしい値が書かれている（位置だけを書く）")
        for m in BARE.finditer(ln):
            if "LLM" in m.group(1) or m.group(1).startswith("A") or m.group(1).startswith("API"):
                # 年版のない ID（表のセルや文中）
                if not re.search(re.escape(m.group(1)) + r":20\d\d", ln[m.start():m.end() + 6]):
                    errs.append(f"{no} 行：ID「{m.group(1)}」に年版がない（例 {m.group(1)}:2025）")
                    break

    if errs:
        print(f"指摘 {len(errs)} 件")
        for e in errs:
            print("-", e)
        return 1
    print(f"指摘 0 件（指摘の行 {len(findings)}、観点ごとの判定の行 {len(judge)}）")
    return 0


def main(argv):
    if len(argv) == 2 and argv[0] == "scan":
        return scan(argv[1])
    if len(argv) == 2 and argv[0] == "report":
        return report(argv[1])
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
