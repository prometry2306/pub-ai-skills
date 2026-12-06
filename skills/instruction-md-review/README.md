# instruction-md-review — 指示用 md の点検

## 何をするスキルか

`CLAUDE.md`、`AGENTS.md`、`SKILL.md`、エージェントの md を、`check.py` で測り、削る・具体化する候補を判定表にし、人が承認した行だけを直し、前後を比べて報告します。

## 役割の切り分け

| スキル | 役割 |
|---|---|
| skill-packaging（このリポジトリには未収録） | スキルを、新しく作る |
| **instruction-md-review** | できあがった指示用 md を、測って整える |
| skill-eval | 前後の動作（通過率、ぶれ）を測る |
| 各スキルの `check.py` | その層の出力を測る（指示用 md は測らない） |

## 動作確認（2026-12-06）

- 実際の指示用の md（非公開）で動かし、W1（200 行超）だけが出た。`@` で読み込む先を含めた実効の大きさも出た
- 指摘も候補もない md（SKILL.md、159 行）では、指摘 0 件、候補 0 件
- 壊した md（name 違い、キーらしい値、リンク切れ、重複、曖昧語、上限のない再試行）：E1〜E3、W2〜W5 が出て、終了コード 1

**未確認**
- 手順全体（判定表、承認、直す、前後の比較）は、まだ通して動かしていない
- E4（取り消せない操作に承認の語がない）は、ファイルのどこかに「確認」「承認」があれば出ない。弱い検査

## 限界

- 機械で測るのは、形だけ。指示が、効いているかは測れない（`skill-eval` と人の目）
- 曖昧語と禁止語は、固定の一覧。意味で判断はしない
- 200 行は、経験値の目安。`--max-lines` で変える
- `AGENTS.md` の W1 は、「削れ」という意味ではない。節ごとに、別ファイルへ移す手もある

## 使い方

```bash
.claude/skills/instruction-md-review/check.py AGENTS.md
```

`-p` で動かすには、`Bash(.claude/skills/instruction-md-review/check.py *)` の許可を、人が足す。

## 関連

- ノウハウ：[playbook/ai-dev/claude-instruction-md-steps/](../../playbook/ai-dev/claude-instruction-md-steps/claude_instruction_md_steps.md)
- [skill-eval](../skill-eval/README.md)、skill-packaging（未収録）
