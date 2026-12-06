#!/usr/bin/env python3
"""スキル・エージェントを、同じ入力で N 回動かし、check の通過率・時間・費用・出力量のばらつきを記録する。

使い方:
  run_eval.py <case.json>                 # 計画を表示するだけ（何も動かさない）
  run_eval.py <case.json> --run [-n 3]    # 実際に動かす（claude -p を N 回。費用と時間がかかる）
  run_eval.py <case.json> --root <dir> ...        # 入力の相対パスの基準を指定（git の外など）
  run_eval.py <case.json> --run --out-dir <dir>   # 出力先（既定: ./eval_runs/<case名>-<時刻>/）

case.json の項目:
  name            ケース名
  prompt          エージェントに渡す指示。{out} は出力ファイル、{run_dir} は実行ごとの作業フォルダ
  inputs          入力ファイルのパス（リポジトリのルートからの相対）。実行ごとの作業フォルダにコピーする
  out             出力ファイル名（作業フォルダの中）
  checks          検査コマンドの配列。{out} と {inputs}（空白区切り）を置換。終了コード 0 を「通過」とする
  count_regex     （任意）出力ファイルで、この正規表現に当てはまる行を数える。件数のばらつきを見る
  agent           （任意）claude --agent に渡す名前
  model           （任意）claude --model に渡す名前
  allowed_tools   （任意）--allowedTools に渡す 1 つの値（例: "Read,Write,Bash(.claude/skills/x/check.py *)"）
  max_budget_usd  （任意）1 回あたりの費用の上限
  n               （任意）既定の回数
終了コード: 0 = 完了（通過率は結果を見る）、2 = 実行できない
"""
import argparse, json, os, re, shutil, subprocess, sys, time, statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or ".")  # --root で変えられる


def load(p):
    c = json.loads(Path(p).read_text(encoding="utf-8"))
    for k in ("name", "prompt", "inputs", "out", "checks"):
        if k not in c:
            sys.exit(f"case.json に {k} がありません")
    return c


def run_one(c, i, run_dir, a):
    run_dir.mkdir(parents=True)
    ins = []
    for p in c["inputs"]:
        src = ROOT / p
        dst = run_dir / src.name
        shutil.copy(src, dst)
        ins.append(str(dst))
    out = run_dir / c["out"]
    prompt = c["prompt"].replace("{out}", str(out)).replace("{run_dir}", str(run_dir)).replace("{inputs}", " ".join(ins))
    cmd = ["claude", "-p", "--output-format", "json", "--permission-mode", "acceptEdits",
           "--no-session-persistence", f"--add-dir={run_dir}"]
    if c.get("agent"): cmd += ["--agent", c["agent"]]
    if a.model or c.get("model"): cmd += ["--model", a.model or c["model"]]
    if c.get("allowed_tools"): cmd += ["--allowedTools", c["allowed_tools"]]
    if c.get("max_budget_usd"): cmd += ["--max-budget-usd", str(c["max_budget_usd"])]
    t0 = time.time()
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=ROOT, timeout=a.timeout)
    sec = time.time() - t0
    res = {"run": i, "exit": r.returncode, "sec": round(sec, 1), "out_exists": out.exists()}
    try:
        j = json.loads(r.stdout)
        res["cost_usd"] = j.get("total_cost_usd")
        res["turns"] = j.get("num_turns")
        res["is_error"] = j.get("is_error")
        (run_dir / "reply.txt").write_text(str(j.get("result", "")), encoding="utf-8")
    except Exception:
        res["parse_error"] = True
        (run_dir / "reply.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    checks = []
    if out.exists():
        text = out.read_text(encoding="utf-8", errors="replace")
        res["out_chars"] = len(text)
        if c.get("count_regex"):
            res["count"] = len(re.findall(c["count_regex"], text, re.M))
        for ck in c["checks"]:
            cc = ck.replace("{out}", str(out)).replace("{inputs}", " ".join(ins))
            p = subprocess.run(cc, shell=True, capture_output=True, text=True, cwd=ROOT)
            lines = (p.stdout + p.stderr).strip().splitlines()
            checks.append({"cmd": ck, "exit": p.returncode, "last": lines[-1] if lines else f"終了コード {p.returncode}"})
    res["checks"] = checks
    res["pass"] = bool(out.exists() and r.returncode == 0 and checks and all(x["exit"] == 0 for x in checks))
    return res


def rng(xs):
    xs = [x for x in xs if x is not None]
    if not xs: return "—"
    return f"{min(xs):g}〜{max(xs):g}（平均 {statistics.mean(xs):.1f}）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("-n", type=int)
    ap.add_argument("--out-dir")
    ap.add_argument("--model")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--root", help="入力の相対パスの基準（既定: git のルート。git の外や、入れ子のフォルダでは指定する）")
    a = ap.parse_args()
    global ROOT
    if a.root: ROOT = Path(a.root).resolve()
    c = load(a.case)
    n = a.n or c.get("n", 3)
    for p in c["inputs"]:
        if not (ROOT / p).exists():
            print(f"入力がありません: {p}"); sys.exit(2)
    if not shutil.which("claude"):
        print("claude コマンドがありません"); sys.exit(2)
    print(f"ケース: {c['name']} ／ 回数: {n} ／ agent: {c.get('agent','（なし）')} ／ model: {a.model or c.get('model','（既定）')}")
    print(f"入力: {', '.join(c['inputs'])}")
    print(f"検査: {'; '.join(c['checks'])}")
    if not a.run:
        print("計画の表示のみ。動かすには --run を付ける（claude -p を %d 回呼ぶ。費用と時間がかかる）" % n)
        return
    base = Path(a.out_dir) if a.out_dir else Path.cwd() / "eval_runs" / f"{c['name']}-{datetime.now():%Y%m%d-%H%M%S}"
    base.mkdir(parents=True)
    results = []
    for i in range(1, n + 1):
        print(f"[{i}/{n}] 実行中…", flush=True)
        try:
            r = run_one(c, i, base / f"run{i}", a)
        except subprocess.TimeoutExpired:
            r = {"run": i, "pass": False, "timeout": True, "checks": []}
        results.append(r)
        print(f"  通過={r['pass']} 時間={r.get('sec')}s 費用={r.get('cost_usd') and round(r['cost_usd'],2)} 件数={r.get('count')} 検査={[x['last'] for x in r['checks']]}", flush=True)
    (base / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = sum(1 for r in results if r["pass"])
    md = [f"# 評価結果：{c['name']}", "",
          f"- 実施：{datetime.now():%Y-%m-%d %H:%M} ／ 回数：{n} ／ 通過：**{ok}/{n}**",
          f"- 時間（秒）：{rng([r.get('sec') for r in results])}",
          f"- 費用（USD、表示値）：{rng([r.get('cost_usd') for r in results])}",
          f"- 出力の件数（count_regex）：{rng([r.get('count') for r in results])}",
          f"- ターン数：{rng([r.get('turns') for r in results])}", "",
          "| 回 | 通過 | 秒 | 費用 | 件数 | 検査の最終行 |", "|---|---|---|---|---|---|"]
    for r in results:
        md.append(f"| {r['run']} | {'○' if r['pass'] else '×'} | {r.get('sec','')} | {round(r['cost_usd'],2) if r.get('cost_usd') is not None else ''} | {r.get('count','')} | {' / '.join(x['last'] for x in r['checks']) or ('タイムアウト' if r.get('timeout') else '出力なし')} |")
    md += ["", "- 通過は、出力ファイルがあり、終了コードが 0 で、全ての検査が 0 のとき。**意味の正しさは測っていない**（人が読み返す）", f"- 各回の出力と返答：`{base}/run*/`"]
    (base / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\n保存先: {base}")


if __name__ == "__main__":
    main()
