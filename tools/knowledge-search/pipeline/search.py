#!/usr/bin/env python3
"""索引を検索する（全文 / 意味 / ハイブリッド）。MCP サーバーからも import して使う想定。

  search.py "フォルダ階層"                 自動（ベクトルがあればハイブリッド、無ければ全文）
  search.py "索引を作り直す方法" -m semantic
  search.py "reindex" -m keyword -k 10
  search.py "検証済みの資料" --status verified --tag セキュリティ --json

全文検索: FTS5 trigram。3文字以上の語は索引で、2文字以下の語は部分一致（LIKE）で探す。
          空白区切りの語は AND。keyword モードでは、足りなければ質問文の3文字片の OR（bm25 順）で補う。
ハイブリッド: AND 一致の全文検索と意味検索の順位を RRF で融合し、ファイル単位にまとめる（曖昧補完はノイズになるため使わない）。
              status: verified を少し優先する。
"""
import argparse
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import embedders  # noqa: E402

RRF_K = 60
VERIFIED_BOOST = 1.1


def _q(s):
    return '"' + s.replace('"', '""') + '"'


def _filters(status, tag, prefix):
    where, args = [], []
    if status:
        where.append("f.status = ?")
        args.append(status)
    if tag:
        where.append("(',' || f.tags || ',') like ?")
        args.append("%," + tag + ",%")
    if prefix:
        where.append("c.path like ?")
        args.append(prefix + "%")
    return where, args


def keyword_ids(db, query, limit, status=None, tag=None, prefix=None, fuzzy=True):
    """全文検索の chunk id を、良い順に返す。fuzzy=False なら AND 一致だけ（曖昧補完をしない）。"""
    fw, fa = _filters(status, tag, prefix)
    terms = query.split()
    longs = [t for t in terms if len(t) >= 3]
    shorts = [t for t in terms if len(t) < 3]
    ids = []

    def add(rows):
        for (cid,) in rows:
            if cid not in ids:
                ids.append(cid)

    like = ["(c.heading || char(10) || c.text) like ?"] * len(shorts)
    like_args = ["%" + t + "%" for t in shorts]
    if longs:
        sql = ("select c.id from chunks_fts join chunks c on c.id = chunks_fts.rowid "
               "join files f on f.path = c.path where chunks_fts match ? ")
        for w in like + fw:
            sql += "and " + w + " "
        sql += "order by bm25(chunks_fts) limit ?"
        add(db.execute(sql, [" AND ".join(_q(t) for t in longs)] + like_args + fa + [limit]))
    elif shorts:
        sql = "select c.id from chunks c join files f on f.path = c.path where " + \
              " and ".join(like + fw) + " order by length(c.text) limit ?"
        add(db.execute(sql, like_args + fa + [limit]))
    flat = "".join(query.split())
    if fuzzy and len(ids) < limit and len(flat) >= 3:
        grams = sorted({flat[i:i + 3] for i in range(len(flat) - 2)})
        sql = ("select c.id from chunks_fts join chunks c on c.id = chunks_fts.rowid "
               "join files f on f.path = c.path where chunks_fts match ? ")
        for w in fw:
            sql += "and " + w + " "
        sql += "order by bm25(chunks_fts) limit ?"
        add(db.execute(sql, [" OR ".join(_q(g) for g in grams)] + fa + [limit]))
    return ids[:limit]


def semantic_ids(db, query, limit, emb, status=None, tag=None, prefix=None):
    fw, fa = _filters(status, tag, prefix)
    qv = emb.encode([query], "query")[0]
    sql = ("select v.chunk_id, v.vec from vectors v join chunks c on c.id = v.chunk_id "
           "join files f on f.path = c.path")
    if fw:
        sql += " where " + " and ".join(fw)
    scored = [(embedders.dot(qv, embedders.from_blob(blob)), cid)
              for cid, blob in db.execute(sql, fa)]
    scored.sort(reverse=True)
    return [cid for _, cid in scored[:limit]]


def load_embedder():
    try:
        m = json.load(open(common.MANIFEST, encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not m.get("vectors"):
        return None
    return embedders.make(m.get("embedder_spec"), os.path.join(common.INDEX_DIR, "models"))


def search(query, mode="auto", k=5, status=None, tag=None, prefix=None, pool=50, emb=None):
    """ファイル単位の結果を返す: [{path,title,status,source,heading,snippet,score,via}]"""
    if not os.path.exists(common.DB_PATH):
        common.die("索引がありません。先に build_index.py を実行してください")
    db = sqlite3.connect(common.DB_PATH)
    if mode == "auto":
        emb = emb or load_embedder()
        mode = "hybrid" if emb else "keyword"
    elif mode in ("semantic", "hybrid"):
        emb = emb or load_embedder()
        if not emb:
            common.die("ベクトルがありません。build_index.py --embedder … で作ってください")
    # ハイブリッドでは曖昧補完（3文字片の OR）を使わない。ノイズが意味検索の順位を崩すため
    kw = keyword_ids(db, query, pool, status, tag, prefix, fuzzy=(mode == "keyword")) \
        if mode in ("keyword", "hybrid") else []
    se = semantic_ids(db, query, pool, emb, status, tag, prefix) if mode in ("semantic", "hybrid") else []

    score, via = {}, {}
    for name, lst in (("keyword", kw), ("semantic", se)):
        for rank, cid in enumerate(lst, 1):
            score[cid] = score.get(cid, 0.0) + 1.0 / (RRF_K + rank)
            via.setdefault(cid, set()).add(name)

    best = {}   # path -> (score, cid)
    info = {}
    for cid, sc in score.items():
        r = db.execute("select c.path, c.heading, c.text, f.title, f.status, f.source "
                       "from chunks c join files f on f.path = c.path where c.id=?", (cid,)).fetchone()
        if not r:
            continue
        path = r[0]
        if r[4] == "verified":
            sc *= VERIFIED_BOOST
        if path not in best or sc > best[path][0]:
            best[path] = (sc, cid)
            info[path] = r
    out = []
    for path, (sc, cid) in sorted(best.items(), key=lambda x: -x[1][0])[:k]:
        r = info[path]
        snippet = " ".join(r[2].split())[:160]
        out.append({"path": path, "title": r[3], "status": r[4], "source": r[5],
                    "heading": r[1], "snippet": snippet, "score": round(sc, 5),
                    "via": "+".join(sorted(via[cid]))})
    db.close()
    return out


def main():
    ap = argparse.ArgumentParser(description="索引を検索する")
    ap.add_argument("query")
    ap.add_argument("-m", "--mode", default="auto",
                    choices=["auto", "keyword", "semantic", "hybrid"])
    ap.add_argument("-k", type=int, default=5, help="返す件数（ファイル単位）")
    ap.add_argument("--status", choices=["verified", "unverified"])
    ap.add_argument("--tag")
    ap.add_argument("--path-prefix", help="このパスで始まるものに限る")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = search(a.query, a.mode, a.k, a.status, a.tag, a.path_prefix)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    if not res:
        print("該当なし")
    for i, r in enumerate(res, 1):
        print("%d. %s  [%s / %s / %.4f]" % (i, r["path"], r["status"], r["via"], r["score"]))
        print("   %s" % r["heading"])
        print("   %s" % r["snippet"])


if __name__ == "__main__":
    main()
