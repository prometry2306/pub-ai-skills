#!/usr/bin/env python3
"""評価問題（40_eval/questions_sample.tsv）で検索方式を比較する。

  eval_search.py                 利用可能な方式すべて（keyword / semantic / hybrid）
  eval_search.py -m keyword      方式を指定
  eval_search.py -v              外れた問題も表示
  eval_search.py -q 40_eval/questions_sample.tsv   問題ファイルを指定（既定: 40_eval/questions_sample.tsv）

指標: Recall@3（上位3件に正解が入る割合）、MRR（正解が最初に出る順位の逆数の平均）、
      Cover@5（上位5件に、正解ファイルの何割が入るか。複数ファイルの問題向け）。ファイル単位で判定する。
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import search as S  # noqa: E402


def load_questions(path=None):
    path = os.path.abspath(path) if path else common.EVAL_TSV
    if not os.path.exists(path):
        common.die("評価問題がありません: " + path)
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("question") and r.get("expected"):
                exp = {x.strip().split("#")[0] for x in r["expected"].split(";") if x.strip()}
                rows.append((r.get("id", ""), r.get("type", ""), r["question"], exp))
    return rows


def main():
    ap = argparse.ArgumentParser(description="検索方式を評価問題で比較する")
    ap.add_argument("-m", "--mode", choices=["keyword", "semantic", "hybrid"])
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("-q", "--questions", help="評価問題の TSV（既定: 40_eval/questions_sample.tsv）")
    a = ap.parse_args()
    qs = load_questions(a.questions)
    if not qs:
        common.die("評価問題が0件です（TSV に question と expected を書いてください）")
    emb = S.load_embedder()
    modes = [a.mode] if a.mode else (["keyword", "semantic", "hybrid"] if emb else ["keyword"])
    print("問題ファイル: %s" % (a.questions or os.path.relpath(common.EVAL_TSV)))
    print("問題数: %d" % len(qs))
    for mode in modes:
        stats = {}   # type -> [n, hit3, rr_sum, cover5_sum]
        misses = []
        for qid, typ, q, exp in qs:
            res = S.search(q, mode=mode, k=10, emb=emb)
            rank = next((i for i, r in enumerate(res, 1) if r["path"] in exp), None)
            cover = len(exp & {r["path"] for r in res[:5]}) / float(len(exp))
            for key in (typ or "-", "全体"):
                s = stats.setdefault(key, [0, 0, 0.0, 0.0])
                s[0] += 1
                s[1] += 1 if rank and rank <= 3 else 0
                s[2] += 1.0 / rank if rank else 0.0
                s[3] += cover
            if not rank or rank > 3:
                misses.append((qid, q, rank, [r["path"] for r in res[:3]]))
        print("\n[%s]" % mode)
        for key in sorted(stats, key=lambda x: (x == "全体", x)):
            n, h, rr, cv = stats[key]
            print("  %-10s n=%-3d Recall@3=%.2f  MRR=%.3f  Cover@5=%.2f" % (key, n, h / n, rr / n, cv / n))
        if a.verbose:
            for qid, q, rank, top in misses:
                print("  外れ %s: %s（正解の順位: %s / 上位: %s）" % (qid, q, rank or "圏外", ", ".join(top)))


if __name__ == "__main__":
    main()
