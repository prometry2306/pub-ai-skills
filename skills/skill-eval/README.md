# skill-eval — スキルとエージェントの評価

## 何をするスキルか

作ったスキルは、1 回動かして終わりになりがちです。`run_eval.py` は、同じ入力で `claude -p` を N 回動かし、機械検査（`check.py` など）の通過率、時間、費用、出力件数のぶれを `summary.md` に残します。

## 役割の切り分け

| スキル | 役割 |
|---|---|
| skill-packaging | スキルを作る |
| 各スキルの `check.py` | 1 つの出力が、規則を満たすか測る |
| **skill-eval** | `check.py` を、N 回の実行にかけ、ぶれを測る |
| 人の読み返し | 意味の正しさを見る（このスキルは測らない） |

## 使い方

```bash
.claude/skills/skill-eval/run_eval.py .claude/skills/skill-eval/cases/support-desk-elicitation.json
```

計画の表示だけです。動かすときは、人の承認を得てから `--run -n 3 --out-dir <場所>` を付けます。

### ケースを足す

`cases/<スキル名>.json` を作ります。項目は `run_eval.py` の冒頭を参照してください。`allowed_tools` に、検査コマンドの実行許可を入れます（複数の値に分けず、1 つの値にまとめる）。

## 動作確認（2026-12-05、2026-12-06）

- 試験用の小さなケース（ファイルに 1 行書かせる、2 回）で、実行、検査、集計、`summary.md` の出力まで動いた
- 本番のケース：架空の打ち合わせから要望一覧を作る（`requirements-elicitation`）を、3 回動かした。3 回とも通過（`check.py` は 0 件）、時間 47〜60 秒、費用は 1 回あたり約 0.3 USD（表示値）、**要望の件数は 13〜16 件とぶれた**。結果は [examples/support-desk/06_eval_summary.md](../../examples/support-desk/06_eval_summary.md)
- 検査が失敗する場合の挙動（通過 ×）は、コード上の確認のみ

## 限界

- 通過は、出力があり、終了コードが 0 で、検査が全て 0 のこと。意味の正しさは測らない
- 費用は、`claude -p` の JSON に出る表示値。サブスクリプションの枠では、実際の請求と一致しない場合がある
- 実行は逐次。N が大きいと、時間がかかる
- 入力は API に送られる。機密の資料は使わない
- `claude -p` の起動は、Claude Code 2.1.337 で確認。許可が足りないと、出力が作られない（`reply.txt` を読む）

## 注意

- ケースの `checks` は、`shell=True` で実行されます。**信頼できるケースのファイルだけ**を実行してください。

## 関連

- ノウハウ：[playbook/ai-dev/claude-eval-monitoring-cost/](../../playbook/ai-dev/claude-eval-monitoring-cost/index.html)
- [requirements-elicitation](../requirements-elicitation/README.md)（最初のケース）、[examples/support-desk/eval_case.json](../../examples/support-desk/eval_case.json)
