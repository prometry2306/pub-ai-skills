# Strands harness（AWS のオープンソースのエージェントハーネス）

> 原本：同じフォルダの `1018_05_aws_strands_harness.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 出典: Publickey「AWS、AIエージェントを自作できるツール『Strandsハーネス』をオープンソースで公開…」（2026-09-29）
- URL: <https://www.publickey1.jp/blog/26/awsaistrandsllm.html>
- 一次情報: Strands の公式ブログ「Introducing Strands harness」（2026-09-21、<https://strandsagents.com/blog/introducing-strands-harness/>）、公式ドキュメント（<https://strandsagents.com/docs/user-guide/harness/>）、npm・PyPI のパッケージ情報
- 二次情報: The Register（<https://www.theregister.com/a/5297915>）の指摘。その他の報道（SiliconANGLE、The New Stack など）は検索結果の要約のみ
- 検証日: 2026-10-18（パッケージは 0.x 版で更新が速い。数値や仕様はこの時点のもの）
- 元ノート: [1018\_memo.md](1018_memo.html)（ニュース一覧の「2. コーディングエージェント・エージェント基盤」）
- 関連ノート: <1018_03_ai_agent_risk.md>（エージェントのリスクと統制）
- 注意: ベンチマークの数値は**AWS 自身の測定**で、第三者の再現は確認していない。コードの取得・実行はしていない（読んだのはブログ、ドキュメント、パッケージ情報のみ）

## 1. 要約

### 1.1 Strands harness とは

エージェントは、LLM と、それを取り巻く「ハーネス」（長期的な記憶、ファイルやネットワークへのアクセス、実行環境、権限の逸脱を防ぐ仕組みなど）で構成される。Strands harness は、このハーネスを**組み込み済みで提供する、すぐ使える汎用エージェント**。数行のコードで動き、モデルを選べ、Linux コンテナが動く環境ならどこにでもデプロイできる。

| 項目 | 内容 | 根拠 |
| --- | --- | --- |
| 提供元 | Amazon Web Services | 公式ブログ |
| 公開日 | 2026-09-21（公式ブログ）。Publickey の記事は 09-29 | 公式ブログ、Publickey |
| 位置づけ | **コーディング専用ではなく汎用エージェント**。Claude Code や Codex のような「すぐ動く」体験を、クラウドでも再現したい要望から作られた | 公式ブログ |
| 土台 | Strands Harness SDK（2026年8月公開）の上に構築。既定値はすべて上書きでき、モデルの差し替え、ツールの追加、SDK レベルまでの部品の置換ができる。コードは利用者のもの | 公式ブログ、Publickey |
| ライセンス | Apache 2.0 | 公式ブログ、npm・PyPI で確認（Publickey の記事には記載なし） |
| 言語 | Python（3.10 以上）、TypeScript | PyPI、npm |
| 現在の版 | Python は 0.3.1、TypeScript は 0.3.0、CLI は 0.2.1（2026-10-18 時点。**1.0 前**） | PyPI、npm のレジストリ |
| リポジトリ | <https://github.com/strands-agents/harness-sdk（npm> のメタデータに記載） | npm |

インストール

```
pip install strands-harness                  # Python
npm install @strands-agents/harness          # TypeScript
npm install -g @strands-agents/cli           # CLI
```

### 1.2 組み込み機能

| 機能 | 内容 |
| --- | --- |
| ツール | シェル、ファイル操作（read / write / edit）、Web アクセス、プログラムによるツール呼び出し、タスク管理（チェックリスト）、環境ツール |
| サブエージェント | 自由度の高いサブタスクを組み込みのサブエージェントに委譲する |
| 長期メモリ | 実行をまたいで保持。セッション ID を指定すると、以前の会話を再開できる |
| スキル | Agent Skills があれば読み込む |
| MCP | MCP サーバーの接続に対応するページがある（詳細は未確認） |
| コンテキスト管理 | 既定で有効。約1,500トークンを超えるツール結果は切り詰める。コンテキストウィンドウの使用率が85%を超えると要約で圧縮する。オーバーフロー時はループ内で回復を試みる。大きなツール結果はファイルに退避し、再利用される部分はキャッシュする |
| プロンプトキャッシュ | 既定で有効 |
| 取り消せない操作への確認 | システムプロンプトに、取り消せない操作の前に確認する指針が含まれる |
| 介入（インターベンション） | ツール呼び出しを制御できるとされるが、詳細は概要ページになく未確認 |

作成されるのは標準の Strands `Agent` で、独自のラッパーはない（ドキュメントの記載）。

### 1.3 対応モデルとデプロイ先

対応モデル（接頭辞で指定）

| 接頭辞 | 提供元 |
| --- | --- |
| `bedrock/` | Amazon Bedrock（既定） |
| `anthropic/` | Anthropic |
| `openai/` | OpenAI |
| `google/` | Google |
| `ollama/` | ローカルの Ollama |
| `litellm/` | LiteLLM |

- モデルの指定文字列を変えるだけで、別のモデルに切り替えられる
- 公式ブログに挙がるデプロイ先の例: Modal、Cloudflare Containers、Azure Container Apps、Google Cloud Run、Amazon ECS、Amazon Bedrock AgentCore。Linux コンテナが動けばよい
- つまり、**AWS に縛られない**（AWS 以外にも置ける）ことが売り。ただし、既定のモデルは Bedrock

### 1.4 使い方

TypeScript（Publickey が掲載した例）

```
import { createHarness } from "@strands-agents/harness";

const agent = await createHarness({ model: "anthropic/claude-opus-5" });
await agent("Research the top three vector databases, compare pricing and limits, and write it up in comparison.md");
```

- モデルを `google/gemini-3.5-flash` や `ollama/llama3.1` に変えれば切り替わる（Publickey の記載）
- 公式ドキュメントの概要ページでは、TypeScript は `createHarness()` を `await` で作り、`agent.invoke()` で実行する形で説明されている。Python は `create_harness()`。**Publickey の例（`agent(...)` と直接呼ぶ形）とドキュメントの説明（`invoke()`）に表記の差がある。** どちらが正しいかは、実際に動かして確認が必要

Strands CLI（Publickey のデモの要約）

1. CLI を起動し「Quickstart」を選ぶ
2. LLM を選ぶ（デモでは Amazon Bedrock 上の Claude Opus 4.8）
3. ツール（シェル、ファイル編集、Web アクセスなど）、プラグイン、外見を設定する
4. エージェントに指示を出す（デモでは Playwright MCP サーバーを追加して、動画のレイテンシを確認させた）
5. 構築したエージェントを、TypeScript または Python のコードとして書き出して保存できる（`/export`）

### 1.5 ベンチマーク（AWS の公表）

| 項目 | 内容 | 出典 |
| --- | --- | --- |
| 測定環境 | Harbor フレームワークを使い、AWS の EC2 上で複数ノードで実行 | 公式ブログ、The Register |
| 比較対象 | Claude Code、Codex、oh-my-pi、OpenCode、DeepSeek のハーネス | The Register |
| 同じ Claude または GPT モデルを使った場合 | 6つのベンチマークで、**トークン消費が28%少ない**。精度は他のハーネスと同等かそれ以上 | 公式ブログ |
| DeepSeek のハーネス | トークン効率は最も高いが、精度は最も低い | 公式ブログ |
| 新しい Fable 5 モデルを使った場合 | Claude Code と比べて**コストが77%少なく**、Terminal-Bench 2.1 のスコアは上回る | 公式ブログ |
| Publickey の記事のグラフ | Strands harness が首位（スコア69.7）、コストは56.29ドルで2位、Claude Code は最下位 | Publickey |
| 性能の理由 | 既定のプロンプトキャッシュとコンテキスト管理の設定（1,500トークンの切り詰め、85%での圧縮、オーバーフロー時の回復） | 公式ブログ |
| 詳細 | Amazon の研究者による論文を後日公開と予告 | 公式ブログ、The Register |

## 2. 検証結果

### 2.1 事実確認（裏が取れたもの）

| 項目 | 結果 | 根拠 |
| --- | --- | --- |
| AWS が公開した、汎用のオープンソースのエージェントハーネスである | 確認 | 公式ブログ（Strands のサイト） |
| ライセンスは Apache 2.0 | 確認 | 公式ブログ、npm と PyPI のメタデータ。**Publickey の記事にはライセンスの記載がなかった** |
| パッケージの実在（`strands-harness`、`@strands-agents/harness`、`@strands-agents/cli`） | 確認 | PyPI、npm のレジストリ |
| 対応モデル（Bedrock、Anthropic、OpenAI、Google、Ollama、LiteLLM） | 確認 | 公式ブログ |
| Linux コンテナが動く任意の環境にデプロイできる | 確認 | 公式ブログ（デプロイ先の例が6つ挙がる） |
| 約1,500トークンの切り詰め、85%での圧縮 | 確認 | 公式ブログ、The Register |
| Strands Harness SDK の上に構築 | 確認 | 公式ブログ、npm のリポジトリ記載（harness-sdk） |
| 長期メモリとセッション ID による再開 | 確認 | 公式ブログ、ドキュメント |

### 2.2 誤り・誇張・注意点

1. **ベンチマークは AWS の自己評価で、比較対象がコーディングエージェントに偏る。** The Register は、AWS がこのハーネスを汎用エージェントと位置づける一方、比較対象はすべてコーディングエージェント（Claude Code、Codex、oh-my-pi、OpenCode、DeepSeek）で、汎用エージェント同士の比較では結果が変わりうること、AWS が自分で採点していて独立した第三者の評価はまだ見当たらないことを指摘している。詳細な結果は後日の論文待ち。「28%少ない」「77%少ない」は、自社の評価条件での数字として読む。
2. **「低コストで高い能力」は、Publickey の記事の書き方より慎重に読む。** Publickey は、Claude Code と比べて Strands harness の方が低コストで高い能力を示したと書くが、同じ記事のグラフではコストは2位（56.29ドル）で、最安ではない。AWS の公式ブログの主張は「同じモデルでトークン消費が28%少ない」「Fable 5 では Claude Code よりコストが77%少ない」というもの。**最安という意味ではない。**
3. **Publickey の記事は、Fable 5 の比較を「Claude Code と Strands harness」に絞っている。** 公式ブログでは、Claude または GPT モデルでの6ベンチマークの結果（28%）と、Fable 5 での結果（77%、Terminal-Bench 2.1）が別の主張として書かれている。Publickey のグラフの条件（どのベンチマークか）は記事から確認できなかった。
4. **サンドボックスと権限制御は、公式ブログでは扱われていない。** 公式ブログは、サンドボックス、権限、ガードレールについて触れていない。ドキュメントの概要ページには、取り消せない操作の前に確認する指針が**システムプロンプトに含まれる**ことと、ツール呼び出しを介入機能で制御できるとの記述があるだけで、詳細は別ページ。サンドボックスは別プロジェクトの「Strands Box」が存在することだけ示されている。**このハーネスはシェルとファイル編集をそのまま持つため、権限の設計は利用者側の責任になる**（3 の総合評価で後述）。システムプロンプトの指針は、権限の制御の代わりにはならない（<1018_03_ai_agent_risk.md> の PocketOS や Replit の事例では、指示があっても実行された）。
5. **AgentCore Harness との関係は、一次情報では確認できなかった。** 検索結果の要約では、AgentCore Harness と Strands harness は同じチームが作ったが、コードベースは別とされる。公式ブログは Amazon Bedrock AgentCore をデプロイ先の一つとして挙げるのみで、比較はない。The Register の記事にも記述がない。**混同しやすいので、AgentCore の機能を Strands harness の機能として読まない。**
6. **1.0 前の版で、変更が入りやすい。** Python は 0.3.1、TypeScript は 0.3.0、CLI は 0.2.1。Strands Harness SDK は2026年8月に公開されたばかりで、harness は9月21日の公開。業務で使うなら、版を固定し、変更履歴を追う前提で選ぶ。
7. **「モデルに依存しない」ことと「同じ品質が出る」ことは別。** モデルの指定を変えるだけで切り替わるが、ツール呼び出しの正確さ、長い作業での挙動、コストはモデルによって変わる。AWS のベンチマークは Claude または GPT での結果で、Ollama などローカルの小型モデルでの性能は示されていない。
8. **MCP、スキル、介入の詳細は、概要ページでは確認できなかった。** 記事のデモは Playwright MCP を追加しているが、設定の方法、権限の扱いは別のページにある。
9. **Publickey の記事は、GitHub のリポジトリへのリンクを含まない。** 一次情報は公式ブログとドキュメント。npm のメタデータからリポジトリが `strands-agents/harness-sdk` であることは分かったが、リポジトリそのものの内容（README、課題、リリース履歴）は確認していない。

### 2.3 確認できなかったもの

| 項目 | 状況 |
| --- | --- |
| サンドボックスの仕組み（Strands Box）と、介入機能の詳細 | 別ページで、取得していない |
| MCP の接続方法と権限 | 同上 |
| モデル指定の形式の詳細（「モデルの選択」ページ） | 同上 |
| 本番運用（デプロイ手順、観測性） | 同上 |
| ベンチマークの詳細、独立した第三者の評価 | 論文は後日公開の予定。第三者の評価は見つからなかった |
| GitHub のリポジトリの内容（README、課題、リリース履歴） | 取得していない |
| AgentCore Harness との関係 | 検索結果の要約のみ。一次情報では未確認 |
| 実機での動作 | コードを取得・実行していないため、未確認 |

## 3. 総合評価

- **位置づけ**: Strands harness は、シェルとファイル操作、Web アクセス、メモリ、スキル、コンテキスト管理を**最初から備えた、すぐ動くエージェント**。コーディングに限らない汎用エージェントを、AWS 以外の環境にも置ける形で作る土台として見る。Claude Code のような完成品を自社のクラウド環境や好きなモデルで再現したい、という要望に合う。
- **既存の選択肢との関係**:

| 状況 | 向くもの |
| --- | --- |
| 自社でエージェントを作り、モデルや置き場所を自由に選びたい | Strands harness（Apache 2.0、Python / TypeScript） |
| コーディングの作業を手元で効率よく進めたい | Claude Code などの完成品 |
| AWS が管理する実行基盤に載せたい | Amazon Bedrock AgentCore へのデプロイ（Strands harness のデプロイ先の一つ） |

- **採用する場合の順序と条件**
  1. 実験用の隔離環境で、小さな業務で動かす。版を固定する（0.x のため）
  2. 自社の業務の評価セットで、現在の方法と比べる。AWS のベンチマークはコーディング系に偏るため、鵜呑みにしない
  3. **権限を設計する。** <1018_03_ai_agent_risk.md> の5ステップに沿って、棚卸し、最小権限、環境の分離、取り消せない操作の人間の承認を決める。シェルとファイル編集を持つため、サンドボックス（隔離したコンテナ）、ネットワークの制限、本番の認証情報を渡さないことが前提
  4. ログと監視、停止の手順を用意する
  5. コスト管理は、月次の上限額と実行回数の上限をアプリ側で持つ
- **コストの観点**: 「28% / 77% 少ない」は、同じモデルでの比較。モデルを切り替えて使う場合は、モデル単価の違いのほうが大きく効く。
- **モデル選択との関係（筆者の整理）**: `litellm/` 接頭辞で LiteLLM に対応するため、LiteLLM を経由して他のモデル提供元に接続できる可能性がある。OpenRouter や Jev Router を経由できるかは、一次情報では確認できていない（未確認）。ルーターを通す場合は、エージェントの長い作業の途中でモデルが切り替わる影響も検討が必要。

## 関連するエージェント（このリポジトリ）

このノートの「ハーネス（記憶、ファイルやネットワークへのアクセス、実行環境）の考え方。既定値を上書きし、ツールを足せる設計」に近い、`agents/` のエージェントです。**対応づけは、このリポジトリの作者の解釈**で、ノートの出典が挙げているものではありません。一覧と共通の規則は、[agents/README.md](../../../agents/README.md)。

| エージェント | パス | このノートとの対応 |
|---|---|---|
| researcher | [agents/researcher.md](../../../agents/researcher.md) | ハーネスの設定にあたる frontmatter の例：`tools`（使える道具）を読み取りと検索に絞る |
| verifier | [agents/verifier.md](../../../agents/verifier.md) | 同上：読み取り中心。書き換えない |
| mock-builder | [agents/mock-builder.md](../../../agents/mock-builder.md) | `permissionMode`、`maxTurns`、`isolation: worktree`、`skills`（読み込むスキル）を指定する例 |
| react-builder | [agents/react-builder.md](../../../agents/react-builder.md) | 同上。`omitClaudeMd: true` で、余計な指示を載せない例 |

## 参考リンク

- Publickey: <https://www.publickey1.jp/blog/26/awsaistrandsllm.html>
- 公式ブログ（Introducing Strands harness）: <https://strandsagents.com/blog/introducing-strands-harness/>
- 公式ドキュメント（harness）: <https://strandsagents.com/docs/user-guide/harness/>
- Strands Harness SDK のドキュメント: <https://strandsagents.com/docs/user-guide/sdk/>
- GitHub（harness-sdk。npm のメタデータより）: <https://github.com/strands-agents/harness-sdk>
- PyPI: <https://pypi.org/project/strands-harness/>
- npm: <https://www.npmjs.com/package/@strands-agents/harness>
- The Register: <https://www.theregister.com/a/5297915>
- AWS Developers の投稿（X）: <https://x.com/awsdevelopers/status/2102137038912770312>
