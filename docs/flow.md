# 全体の流れ

打ち合わせの文字起こしから、資料までの流れです。四角は成果物、角の丸い枠は、使うスキルとエージェントです。**人が行うこと**（確認、承認）は、六角形で示します。

## 1. 成果物の流れ（上流から資料まで）

```mermaid
flowchart LR
    T["文字起こし<br/>(01_transcript.md)"]
    R["要望一覧<br/>R-001…<br/>原文の引用つき"]
    Q["要件<br/>FR / NFR<br/>受け入れ条件つき"]
    D["画面設計書<br/>(YAML)"]
    M["html モック<br/>各画面に要件番号を記録"]
    A["React 版<br/>各画面に要件番号を記録"]
    P["資料<br/>slide html / pptx"]

    H1{{"人が確認"}}
    H2{{"人が承認"}}

    T --> R
    R --> H1 --> H2 --> Q
    Q --> D
    Q --> M
    M --> A
    D --> A
    Q --> P

    S1(["requirements-elicitation"])
    S2(["requirements-spec<br/>requirements-writer"])
    S3(["screen-spec-review<br/>screen-autotest<br/>grilling"])
    S4(["mock-conventions<br/>mock-builder"])
    S5(["react-conventions<br/>react-builder"])
    S6(["slide-html / slide-builder<br/>pptx-build / ppt-builder"])

    S1 -.-> R
    S2 -.-> Q
    S3 -.-> D
    S4 -.-> M
    S5 -.-> A
    S6 -.-> P
```

## 2. 追跡の検査と、品質の確認

```mermaid
flowchart TB
    subgraph CHAIN["要望 → 要件 → モック → React"]
        direction LR
        c1["要望"] --> c2["要件"] --> c3["モック"] --> c4["React"]
    end

    TR(["traceability-check<br/>消えた要望、孤立した画面、<br/>承認前の実装を報告（読み取りのみ）"])
    CHAIN -.- TR

    subgraph QA["各スキルの確認"]
        direction TB
        CK["check.py<br/>引用、数値、はみ出し、<br/>要件番号などを機械で測る"]
        EV["skill-eval<br/>同じ入力で複数回動かし、<br/>ぶれを測る"]
        IM["instruction-md-review<br/>指示 md の点検"]
        DR["deck-review<br/>既存の資料の点検"]
    end
```

## 3. 道具の置き場

```mermaid
flowchart LR
    REPO["pub-ai-skills"]
    REPO --> SK["skills/<br/>スキル 14 本<br/>(SKILL.md, README.md, check.py)"]
    REPO --> AG["agents/<br/>エージェント 8 種"]
    REPO --> EX["examples/support-desk/<br/>架空の案件の通しの例"]
    REPO --> PB["playbook/<br/>ノウハウ集、設計の基準集"]
    REPO --> TL["tools/<br/>検索基盤、補助スクリプト"]

    SK -- "コピーして使う<br/>.claude/skills/" --> USE["自分のプロジェクト"]
    AG -- "コピーして使う<br/>.claude/agents/" --> USE
    EX -. "動かした結果を見る" .-> SK
```

## 読み方

- 承認（要望、要件）は、**人の仕事**です。例の「承認済み」は、例のための仮のものです。
- 各段階に、機械の検査（`check.py`）があります。測れないこと（意味の正しさ）は、人の読み返しが要ります。
- 確認した範囲と、していない範囲は、各スキルの README の「動作確認」「限界」を参照してください。
