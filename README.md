# AI 駆動開発の道具箱（スキル、エージェント、ノウハウ、通しの例）

> **English summary.** A toolbox for AI-assisted software delivery with Claude Code: skills and agents that turn meeting transcripts into traceable requirements, screen specs, mocks, a small React app and slide decks — each step checked by a script (`check.py`) — plus a playbook of AI-driven development know-how and a fully worked, fictional example. Documentation is mainly in Japanese. License: MIT. Copyright (c) 2026 合同会社プロメトリ.

打ち合わせの文字起こしから、要望、要件、画面設計、モック、React の実装、資料までを、AI と一緒に進めるための**スキル（手順書）とエージェント**、AI 駆動開発の**ノウハウ集**、それらを**架空の案件で通した例**をまとめています。

## 3 つの強み

| 強み | 中身 | 見る場所 |
|---|---|---|
| **上流工程を、AI で整理する** | 文字起こし → 要望一覧（原文の引用つき）→ 要件（受け入れ条件つき）→ 追跡の検査。承認は、人が行う | [skills/requirements-elicitation](skills/requirements-elicitation/README.md)、[requirements-spec](skills/requirements-spec/README.md)、[traceability-check](skills/traceability-check/README.md) |
| **機械で測る** | 各スキルに、結果を測る `check.py` がある。引用が原文にあるか、数値を作っていないか、はみ出していないか。測れないことは、README に書く | 各スキルの README の「動作確認」「限界」 |
| **資料を作って、点検する** | md から slide html、pptx を作る。既存の資料の縦読みを点検する | [skills/slide-html](skills/slide-html/README.md)、[pptx-build](skills/pptx-build/README.md)、[deck-review](skills/deck-review/README.md) |

### 設計と実装

3 つの強みに加えて、画面設計と実装のスキルがあります。いずれも、架空の例で 1 回ずつ確認した範囲です（各 README の「動作確認」「限界」）。

| 分野 | 中身 | 見る場所 |
|---|---|---|
| 設計 | 画面設計書（YAML）の点検（指摘を重大度つきで出す）、設計書から試験項目の起こし、採番、カバレッジの突合。判断が要る点は、尋問（`grilling`）へ渡す | [screen-spec-review](skills/screen-spec-review/README.md)、[screen-autotest](skills/screen-autotest/README.md)、[grilling](skills/grilling/README.md) |
| 実装 | html モックと、小さな React 版に、画面を足す規則。各画面に要件番号を記録し、API は窓口だけから呼ぶ | [mock-conventions](skills/mock-conventions/README.md)、[react-conventions](skills/react-conventions/README.md) |

## 全体の流れ

```mermaid
flowchart LR
    T["打ち合わせ<br/>文字起こし"]
    R["要望一覧<br/>R-001…<br/>引用つき"]
    Q["要件<br/>FR-001…<br/>受け入れ条件"]
    D["画面設計書（YAML）<br/>点検 → 試験項目"]
    I["html モック / React<br/>画面ごとに要件番号を記録"]
    P["資料<br/>slide html / pptx"]

    T --> R --> Q --> D --> I --> P

    H1{{"人が確認"}}
    H2{{"人が承認"}}
    TR(["追跡の検査<br/>traceability-check"])

    T -.- H1 -.- R
    R -.- H2 -.- Q
    Q -.- TR -.- I

    EV(["スキルの評価：skill-eval"])
    IM(["指示 md の点検：instruction-md-review"])
    I ~~~ EV
    I ~~~ IM
```

図で見る：[docs/flow.md](docs/flow.md)（成果物の流れ、追跡の検査と品質の確認、道具の置き場）。

## まず見る：通しの例

[examples/support-desk/](examples/README.md)：架空の通販会社の、返品・交換の受付画面を題材に、文字起こしから資料まで、実際にスキルを動かした結果です。決められないことを、決めずに残している点、同じ入力で 3 回動かすと件数がぶれた点も、そのまま載せています。

## フォルダ

| フォルダ | 内容 |
|---|---|
| [skills/](skills/README.md) | スキル（SKILL.md と README.md、検査の `check.py`） |
| [agents/](agents/README.md) | エージェント 8 種 |
| [examples/](examples/README.md) | 架空の案件の、通しの例 |
| [playbook/](playbook/README.md) | ノウハウ集と、設計の基準集 |
| [tools/](tools/README.md) | 補助の道具（検索基盤、スクリプト） |

## 使いかた

スキルは、Claude Code の `.claude/skills/<名前>/` に置くと使えます。このリポジトリの `skills/<名前>/` を、そのままコピーしてください。エージェントは、`agents/*.md` を `.claude/agents/` に置きます。詳しくは [skills/README.md](skills/README.md)。

## 注意

- 文書の多くは日本語です
- 各スキルは、**動かして確認した範囲と、していない範囲を、README に分けて書いています**。確認は、限られた回数です。傾向や、一般の効果を保証するものではありません
- 必要な環境：Python 3、Node.js（`examples/` の React 版）。作者は macOS で確認しています（`tools/scripts/capture_shots.py` は macOS 専用）
- 無保証です（MIT の免責のとおり）。スクリプトの実行は、内容を読んで、自分の環境で試してから使ってください
- 外部へ文字列や画像を送る処理があります（`tools/scripts/image_to_text.py` は、画像を外部の API に送ります。`tools/knowledge-search` で API の埋め込みモデルを選ぶと、本文が外部に送られます）。機密を含む資料には使わないでください
- 「通しの例」は、すべて架空です。実在の会社、人物、案件とは関係がありません
- 要望、要件の「承認済み」は、例のための仮のものです。実際の運用では、人が確認して書き換えます

### 確認の状況と、既知の問題（2026-12-06 時点）

**再実行して確認したもの：** `examples/support-desk/` の試験（vitest、playwright の 1 本）、`knowledge-search` の全文検索と疑似ベクトル（hash）、`safe-aws-operation` の `check_account.py`（実際の AWS で、読み取りのみ）。

**前回の記録のままで、今回は再実行していないもの：** `knowledge-search` の本物の埋め込みモデル、MCP 接続、PDF の取り込み、`screen-spec-review`、ビルド。Claude Code からの MCP 接続は、一度も確認していません。

**既知の問題：**

- 設計スキルの指摘（`examples/support-desk/` の S001 に 12 件、S003 に 9 件）は、人が見て決めていません。そのうち、通信に失敗したとき、ボタンが元に戻らない欠陥の疑いは、直していません。
- 設計書と実装の食い違い 5 件は、記録しただけで、直していません（試験では、既知の食い違いとして扱っています）。
- 画面は 3 つ、playwright の試験は 1 本（Chrome のみ）と、規模が小さい例です。
- 観点チェックの記録は、作者の自己確認で、第三者の確認は受けていません。


## ライセンス

MIT（[LICENSE](LICENSE)）。取り込んだ原典の表示は [NOTICE.md](NOTICE.md)。
