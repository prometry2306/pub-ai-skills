#!/usr/bin/env python3
"""索引（全文検索 + ベクトル）を作る。差分更新に対応。

  build_index.py                        全文検索のみ
  build_index.py --embedder hash        ベクトルも作る（hash: 疑似ベクトル。配管の確認用）
  build_index.py --embedder st:BAAI/bge-m3   sentence-transformers のモデルで作る
  build_index.py --rebuild              作り直す

対象は index_scope.txt（検索基盤のフォルダ直下）で決まる。出力は 30_index/ （knowledge.sqlite, manifest.json）。
起点は環境変数 KNOWLEDGE_ROOT（既定: このフォルダ）、基盤のフォルダは KNOWLEDGE_HOME（既定: このフォルダ）。
チャンク設定か埋め込みモデルが変わった場合は、自動で作り直す。
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import embedders  # noqa: E402

SCHEMA = """
create table meta(key text primary key, value text);
create table files(path text primary key, hash text, title text, status text,
                   source text, tags text, lang text);
create table chunks(id integer primary key, path text, ord integer, heading text, text text);
create index chunks_path on chunks(path);
create virtual table chunks_fts using fts5(body, tokenize='trigram');
create table vectors(chunk_id integer primary key, vec blob);
"""


def open_db(path):
    return sqlite3.connect(path)


def get_meta(db, key):
    try:
        r = db.execute("select value from meta where key=?", (key,)).fetchone()
    except sqlite3.OperationalError:
        return None
    return r[0] if r else None


def drop_file(db, path):
    ids = [r[0] for r in db.execute("select id from chunks where path=?", (path,))]
    for i in ids:
        db.execute("delete from chunks_fts where rowid=?", (i,))
        db.execute("delete from vectors where chunk_id=?", (i,))
    db.execute("delete from chunks where path=?", (path,))
    db.execute("delete from files where path=?", (path,))


def main():
    ap = argparse.ArgumentParser(description="索引（全文検索 + ベクトル）を作る")
    ap.add_argument("--embedder", default="none", help="none / hash / st:<モデル名>")
    ap.add_argument("--max-chars", type=int, default=700, help="チャンクの最大文字数")
    ap.add_argument("--overlap", type=int, default=80, help="チャンクの重なり文字数")
    ap.add_argument("--rebuild", action="store_true", help="作り直す")
    a = ap.parse_args()

    os.makedirs(common.INDEX_DIR, exist_ok=True)
    emb = embedders.make(a.embedder, os.path.join(common.INDEX_DIR, "models"))
    sig = "%s|%d|%d|%s" % ("trigram", a.max_chars, a.overlap, emb.name if emb else "none")

    if a.rebuild and os.path.exists(common.DB_PATH):
        os.remove(common.DB_PATH)
    db = open_db(common.DB_PATH)
    if get_meta(db, "signature") != sig:
        if get_meta(db, "signature") is not None:
            print("設定またはモデルが変わったため、作り直します。")
        db.close()
        if os.path.exists(common.DB_PATH):
            os.remove(common.DB_PATH)
        db = open_db(common.DB_PATH)
        db.executescript(SCHEMA)
        db.execute("insert into meta values('signature', ?)", (sig,))
        db.commit()

    files = common.scoped_files()
    known = {r[0]: r[1] for r in db.execute("select path, hash from files")}
    for gone in sorted(set(known) - set(files)):
        drop_file(db, gone)
        print("  削除: " + gone)

    changed = 0
    for rel in files:
        raw = open(os.path.join(common.ROOT, rel), encoding="utf-8").read()
        h = common.sha1(raw)
        if known.get(rel) == h:
            continue
        drop_file(db, rel)
        meta, body = common.parse_front_matter(raw)
        title = meta.get("title") or next(
            (m.group(2) for m in map(common.HEADING.match, body.splitlines()) if m),
            os.path.splitext(os.path.basename(rel))[0])
        chunks = common.chunk_markdown(body, title, a.max_chars, a.overlap)
        tags = meta.get("tags", [])
        db.execute("insert into files values(?,?,?,?,?,?,?)",
                   (rel, h, title, meta.get("status", "unverified"),
                    meta.get("source", ""), ",".join(tags) if isinstance(tags, list) else str(tags),
                    meta.get("lang", "")))
        ids = []
        for n, c in enumerate(chunks):
            cur = db.execute("insert into chunks(path, ord, heading, text) values(?,?,?,?)",
                             (rel, n, c["heading"], c["text"]))
            ids.append(cur.lastrowid)
            db.execute("insert into chunks_fts(rowid, body) values(?,?)",
                       (cur.lastrowid, c["heading"] + "\n" + c["text"]))
        if emb and chunks:
            texts = [c["heading"] + "\n" + c["text"] for c in chunks]
            for s in range(0, len(texts), 32):
                for cid, v in zip(ids[s:s + 32], emb.encode(texts[s:s + 32], "passage")):
                    db.execute("insert into vectors values(?,?)", (cid, embedders.to_blob(v)))
        changed += 1
        print("  索引: %s（%d チャンク）" % (rel, len(chunks)))
    db.commit()

    n_files = db.execute("select count(*) from files").fetchone()[0]
    n_chunks = db.execute("select count(*) from chunks").fetchone()[0]
    n_vec = db.execute("select count(*) from vectors").fetchone()[0]
    manifest = {
        "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "signature": sig,
        "embedder": emb.name if emb else "none",
        "embedder_spec": a.embedder,
        "dim": emb.dim if emb else 0,
        "max_chars": a.max_chars, "overlap": a.overlap,
        "files": n_files, "chunks": n_chunks, "vectors": n_vec,
        "file_hashes": {r[0]: r[1] for r in db.execute("select path, hash from files")},
    }
    with open(common.MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    db.close()
    print("完了: ファイル %d / チャンク %d / ベクトル %d（今回更新 %d ファイル）"
          % (n_files, n_chunks, n_vec, changed))
    if emb is None:
        print("注意: ベクトルを作っていません（--embedder で指定）。意味検索は使えません。")
    elif a.embedder == "hash":
        print("注意: hash は疑似ベクトルです。意味検索の評価には st:<モデル名> を使ってください。")


if __name__ == "__main__":
    main()
