# 無料で学べるAI学習・開発リソース13選

- 作成日：2026/11/21

---

## 1. 結論

> **AIエージェント開発を学ぶなら 5（Microsoft）・6（Hugging Face）・11（CrewAI）。**
> **実装例を調べるなら 3・7・8・13。**

プロンプトの基礎を固めるなら 1 から入り、体系的な辞書として 9 を引く。理論を土台から理解したい場合のみ 10 に進む。

---

## 2. 目的別の分類

### A. プロンプト・Claude の基礎

| # | リソース | 提供元 | 内容 | 対象 |
| --- | --- | --- | --- | --- |
| 1 | [prompt-eng-interactive-tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial) | Anthropic | プロンプトの書き方を演習形式で学ぶ対話型チュートリアル | 初学者 |
| 2 | [courses](https://github.com/anthropics/courses) | Anthropic | プロンプトの基礎からAIエージェントの構築・管理までの教材 | 初学者〜中級 |
| 9 | [Prompt-Engineering-Guide](https://github.com/dair-ai/Prompt-Engineering-Guide) | DAIR.AI | プロンプト手法と研究成果をまとめた包括ガイド | 全員（辞書的） |

### B. 生成AI・エージェントの入門コース

| # | リソース | 提供元 | 内容 | 対象 |
| --- | --- | --- | --- | --- |
| 4 | [generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | Microsoft | 21レッスンで生成AIの基本からアプリ開発まで | 初学者 |
| 5 | [ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | Microsoft | AIエージェントの設計・構築、マルチエージェントの仕組み | 初学者〜中級 |
| 6 | [agents-course](https://github.com/huggingface/agents-course) | Hugging Face | AIエージェントを基礎から学ぶ無料コース。認定証あり | 初学者〜中級 |

### C. エージェント・フレームワーク

| # | リソース | 提供元 | 内容 | 対象 |
| --- | --- | --- | --- | --- |
| 11 | [crewAI](https://github.com/crewAIInc/crewAI) | CrewAI | 役割を持つ複数エージェントをチームとして協調させるフレームワーク | 開発者 |
| 12 | [autogen](https://github.com/microsoft/autogen) | Microsoft | 複数エージェントを連携させ複雑なタスクを実行するフレームワーク | 開発者 |

### D. API 実装例・サンプル集（ベンダー別・横断）

| # | リソース | 提供元 | 内容 | 対象 |
| --- | --- | --- | --- | --- |
| 3 | [claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | Anthropic | Claude API の実践的なコードサンプル・レシピ集（旧 Anthropic Cookbook） | 開発者 |
| 7 | [generative-ai](https://github.com/GoogleCloudPlatform/generative-ai) | Google Cloud | Google Cloud の生成AIサービスを使うノートブック・サンプル | 開発者 |
| 8 | [openai-cookbook](https://github.com/openai/openai-cookbook) | OpenAI | OpenAI API の一般的なタスクの実装例・サンプル | 開発者 |
| 13 | [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) | Shubhamsaboo | LLM・RAG・エージェントを使ったアプリのサンプル集 | 開発者 |

### E. 基礎理論

| # | リソース | 提供元 | 内容 | 対象 |
| --- | --- | --- | --- | --- |
| 10 | [nn-zero-to-hero](https://github.com/karpathy/nn-zero-to-hero) | Andrej Karpathy | ニューラルネットワークをコードを書きながらゼロから理解する | 基礎理論志向 |

---

## 3. 用途別おすすめ

| やりたいこと | まず見る | 次に見る |
| --- | --- | --- |
| プロンプトの基礎を身につける | 1 | 2、9 |
| 生成AI全般を体系的に学ぶ | 4 | 2 |
| **AIエージェントを設計・構築する** | 5、6 | 11、12 |
| 複数エージェントの協調を試す | 11 | 12 |
| API の実装例を調べる | 3（Claude）、8（OpenAI）、7（Google Cloud） | 13 |
| アプリの具体例からアイデアを得る | 13 | 3、8 |
| 仕組みを根本から理解する | 10 | — |

---

## 4. 本系列での使いどころ

- **フェーズ1〜2（診断・土台構築）**：クライアントの初学者向け予習として 1・4 を案内する。[01](01_harness-guide.md) のハーネスの話と合わせ、5 でエージェントの構成要素を補足できる
- **フェーズ3（暗黙知のスキル化）**：9 をプロンプト設計の参照辞書に、3・8 を指示文の実装例に使う
- **レビューア育成（[11](11_reviewer-development.md)）**：AI出力を評価する側にも、エージェントの仕組み（5・6）の理解が要る

---

## 5. 留意点・未確認事項

- 元の一覧は生成AIが作成したもの。**各リポジトリの存在・内容・最終更新は個別に確認していない**（URL の追跡パラメータは除去済み）
- 12（AutoGen）は、Microsoft が後継のエージェント基盤へ軸足を移している可能性がある。採用前に公式の現状を要確認
- 対象の「初学者／開発者」は元の説明からの目安。難易度は実際に触って校正が要る
- 日本語対応の有無は未確認。研修で配る場合は、日本語で読めるか先に確かめる
- フレームワーク（11・12）は変化が速い。学習目的では、まず 5・6 で概念を押さえてから触る
