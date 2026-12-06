# deck-review — 既存の資料の点検

## 何をするスキルか

既存の pptx、slide html を、書き換えずに点検します。`check.py` が、見出しの縦読み、スライドごとの字数と図表、形の候補（題だけの見出し、重複、仮の文字、ほぼ空、文字だけの連続）を取り出します。つながりの判断と、提案は、人と Claude が行います。

## 役割の切り分け

| スキル | 役割 |
|---|---|
| slide-html、pptx-build | 資料を、新しく作る。それぞれの `check.py` は、自分で作った資料の完成を測る |
| **deck-review** | **既存の資料を、書き換えずに点検する**。`--layout` で、上の 2 つの検査も続けて動かす |
| verifier | 事実を、一次情報に当てる（このスキルは見ない） |

## 動作確認（2026-12-06）

- 実際の資料（pptx と slide html。非公開）で動かし、縦読みを取り出し、候補を出せた
- 公開用の例：[examples/support-desk/07_deck.html](../../examples/support-desk/07_deck.html)（8 枚）では、候補 0 件、既存の検査も指摘 0 件

**ノイズ**
- pptx の C5 は、段落を数えるため、プロンプトの全文のスライドなどで、多めに出る
- C3 の「要確認」は、資料の用語として使われている場合があり、仮の文字ではない（人が見て分ける）
- C2 の同じ見出しは、章の表紙の繰り返しで、意図したものの場合がある

**未確認**
- 縦読みから、提案を返す手順全体は、まだ通して動かしていない
- pptx の見出しは、タイトルのプレースホルダーから取る。ない場合は、最初の文字枠。テンプレートによっては、ずれる

## 限界

- 機械で取り出すのは、骨格まで。話が通るか、提案が妥当かは、人と Claude の読みによる
- 見た目、図の中の文字、事実の正しさは測らない
- 題の形の判定は、語尾の固定の一覧。主張の文でも、「課題」で終わるなど、誤って出る場合がある

## 使い方

```bash
.claude/skills/deck-review/check.py <資料.pptx|資料.html> --layout
```

`-p` で動かすには、`Bash(.claude/skills/deck-review/check.py *)` の許可を、人が足す。

## 関連

- [slide-html](../slide-html/README.md)、[pptx-build](../pptx-build/README.md)
- ノウハウ：[playbook/slides/slide-core-principles/](../../playbook/slides/slide-core-principles/slide_core_principles.md)
