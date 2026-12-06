"""knowledge_pipeline の共通処理: パス、索引対象の解決、front matter、チャンク分割。"""
import hashlib
import os
import re

# 検索基盤のフォルダ（KNOW）: 既定はこのフォルダ（tools/knowledge-search/）自身。
#   環境変数 KNOWLEDGE_HOME で変えられる。
# 索引対象を探す起点（ROOT）: 既定は KNOW。環境変数 KNOWLEDGE_ROOT で変えられる
#   （例: リポジトリ全体を対象にするときは、リポジトリのルートを指定する）。
#   index_scope.txt の glob と、索引に載るパスは、ROOT からの相対パス。
_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOW = os.path.abspath(os.environ.get("KNOWLEDGE_HOME") or _HERE)
ROOT = os.path.abspath(os.environ.get("KNOWLEDGE_ROOT") or KNOW)
SOURCES = os.path.join(KNOW, "10_sources")
MARKDOWN = os.path.join(KNOW, "20_markdown")
INBOX = os.path.join(MARKDOWN, "_inbox")
INDEX_DIR = os.path.join(KNOW, "30_index")
DB_PATH = os.path.join(INDEX_DIR, "knowledge.sqlite")
MANIFEST = os.path.join(INDEX_DIR, "manifest.json")
EVAL_TSV = os.path.join(KNOW, "40_eval", "questions_sample.tsv")
SCOPE_FILE = os.path.join(KNOW, "index_scope.txt")

# 走査しないディレクトリ（索引対象になりえない巨大・生成物）
WALK_SKIP = {".git", ".venv", "venv", "__pycache__", "node_modules", "repos",
             "10_sources", "30_index"}


def die(msg):
    raise SystemExit("エラー: " + msg)


# ---------------------------------------------------------------- 索引対象
def glob_to_regex(pat):
    """** を含む glob を正規表現にする（ルート相対・/ 区切り）。"""
    i, out = 0, ""
    while i < len(pat):
        c = pat[i]
        if pat.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pat.startswith("**", i):
            out += ".*"
            i += 2
        elif c == "*":
            out += "[^/]*"
            i += 1
        elif c == "?":
            out += "[^/]"
            i += 1
        elif c == "[":
            j = pat.find("]", i)
            if j == -1:
                out += re.escape(c)
                i += 1
            else:
                out += pat[i:j + 1]
                i = j + 1
        else:
            out += re.escape(c)
            i += 1
    return re.compile("^" + out + "$")


def load_scope(path=SCOPE_FILE):
    rules = []
    for ln in open(path, encoding="utf-8"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        sign, pat = ln[0], ln[1:].strip()
        if sign in "+-" and pat:
            rules.append((sign, glob_to_regex(pat)))
    return rules


def in_scope(rel, rules):
    ok = False
    for sign, rx in rules:
        if rx.match(rel):
            ok = (sign == "+")
    return ok


def scoped_files():
    """索引対象の Markdown をルート相対パスで返す。"""
    rules = load_scope()
    found = []
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in WALK_SKIP)
        for fn in sorted(files):
            if not fn.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            if in_scope(rel, rules):
                found.append(rel)
    return found


# ---------------------------------------------------------------- front matter
def parse_front_matter(text):
    """先頭の --- ... --- を読む。簡易 YAML（key: value、[a, b] のリスト）のみ対応。"""
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return meta, text
    for ln in m.group(1).splitlines():
        ln = re.sub(r"\s+#.*$", "", ln)
        if ":" not in ln or ln.startswith(" "):
            continue
        k, v = ln.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = v.strip("\"'")
    return meta, text[m.end():]


def sha1(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha1(data).hexdigest()


# ---------------------------------------------------------------- チャンク分割
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def split_blocks(lines):
    """空行で区切るが、コードフェンス内・表は途中で切らない。"""
    blocks, cur, fence = [], [], False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            fence = not fence
        if not ln.strip() and not fence:
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            cur.append(ln)
    if cur:
        blocks.append("\n".join(cur))
    return blocks


def pack(blocks, max_chars, overlap):
    """ブロックを max_chars 程度にまとめる。長すぎるブロックは行単位で分ける。"""
    pieces = []
    for b in blocks:
        if len(b) <= max_chars:
            pieces.append(b)
            continue
        buf = ""
        for ln in b.split("\n"):
            while len(ln) > max_chars:       # 改行のない長文
                if buf:
                    pieces.append(buf)
                    buf = ""
                pieces.append(ln[:max_chars])
                ln = ln[max_chars:]
            if buf and len(buf) + len(ln) + 1 > max_chars:
                pieces.append(buf)
                buf = ""
            buf = (buf + "\n" + ln) if buf else ln
        if buf:
            pieces.append(buf)
    chunks, cur = [], ""
    for p in pieces:
        if cur and len(cur) + len(p) + 2 > max_chars:
            chunks.append(cur)
            tail = cur[-overlap:] if overlap else ""
            cur = (tail + "\n\n" + p) if tail else p
        else:
            cur = (cur + "\n\n" + p) if cur else p
    if cur.strip():
        chunks.append(cur)
    return chunks


def chunk_markdown(body, title, max_chars=700, overlap=80):
    """見出し単位に分け、各チャンクの先頭に『タイトル > 見出しの道筋』を付ける。"""
    sections, stack, cur_lines = [], [], []
    fence = False

    def flush():
        if any(x.strip() for x in cur_lines):
            path = [title] + [h for _, h in stack if h != title]   # タイトルと同じ見出しは重ねない
            sections.append((" > ".join(path), list(cur_lines)))

    for ln in body.splitlines():
        if ln.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else HEADING.match(ln)
        if m:
            flush()
            cur_lines.clear()
            level = len(m.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, m.group(2)))
        else:
            cur_lines.append(ln)
    flush()
    out = []
    for heading, lines in sections:
        for piece in pack(split_blocks(lines), max_chars, overlap):
            out.append({"heading": heading, "text": piece.strip()})
    return out
