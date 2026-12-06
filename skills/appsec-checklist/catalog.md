# catalog — チェック観点の一覧（ID、名称、確かめる問い）

SKILL.md から参照する一覧です。**ID と英語の名称は、各資料の公式のもの**（版は、見出しのとおり）。「確かめる問い」は、このスキルの作者が自分の言葉で書いた、コードや設計に当てる問いです（資料の本文の写しではありません）。引用するときは、`A01:2025` のように、**年版つきの ID** を書きます。LLM Top 10 は、2025 年版と 2026 年版で、同じ番号が別の項目を指します。

## 1. Web アプリ：Top 10:2025（`WEB`）

| ID | 名称 | 確かめる問い |
|---|---|---|
| A01:2025 | Broken Access Control | 各エンドポイントで、「誰が、どの対象に」を、サーバー側で確認しているか。他人の ID を指定して、取得、更新できないか。利用者が指定した URL を、サーバーが取得していないか（SSRF） |
| A02:2025 | Security Misconfiguration | 本番で、デバッグ、詳細なエラー、公開された管理画面、広すぎる CORS、既定のパスワードが残っていないか |
| A03:2025 | Software Supply Chain Failures | 依存の版を固定し、出所を確かめているか。ビルド、配布の権限と、ベースイメージは管理されているか |
| A04:2025 | Cryptographic Failures | 機微なデータを、保存時、通信時に暗号化しているか。パスワードに、専用のハッシュを使っているか。鍵が、コードに書かれていないか |
| A05:2025 | Injection | 外部の入力を、文字列の結合で、SQL、OS コマンド、HTML、テンプレートに渡していないか |
| A06:2025 | Insecure Design | 回数制限、業務上の不正（二重の申請、順序の飛ばし）、一括代入の防止が、設計に含まれているか |
| A07:2025 | Authentication Failures | 総当たりの対策、トークンの有効期限と署名の検証、パスワードの再設定の安全性は、あるか |
| A08:2025 | Software or Data Integrity Failures | 信頼できないデータを、復元（pickle、yaml.load）していないか。更新物と Webhook の署名を、検証しているか |
| A09:2025 | Security Logging and Alerting Failures | 認証、認可の失敗を記録し、検知して人に届くか。ログに、秘密を出していないか |
| A10:2025 | Mishandling of Exceptional Conditions | 例外を握りつぶしていないか。認可の判定は、失敗したとき閉じる側（fail-closed）か。外部呼び出しに、タイムアウトがあるか |

## 2. API：API Security Top 10:2023（`API`）

| ID | 名称 | 確かめる問い |
|---|---|---|
| API1:2023 | Broken Object Level Authorization | ID を受け取る各操作で、その対象の所有者を確認しているか |
| API2:2023 | Broken Authentication | 認証の経路（ログイン、トークン発行、再設定）に、弱い点はないか |
| API3:2023 | Broken Object Property Level Authorization | 返す項目、更新できる項目を、権限ごとに絞っているか（余分な項目の露出、一括代入） |
| API4:2023 | Unrestricted Resource Consumption | 要求の大きさ、頻度、件数、実行時間、費用に、上限があるか |
| API5:2023 | Broken Function Level Authorization | 管理用の機能に、一般の利用者が、到達できないか。メソッドごとに確認しているか |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | 購入、投稿、登録などの業務の流れが、自動化で悪用されないか |
| API7:2023 | Server Side Request Forgery | 利用者が指定した URL を取得するとき、宛先を許可リストで制限しているか |
| API8:2023 | Security Misconfiguration | API とその周辺（ヘッダー、CORS、TLS、エラー表示）の設定は、安全か |
| API9:2023 | Improper Inventory Management | 古い版、試験用、文書にないエンドポイントが、公開されたまま残っていないか |
| API10:2023 | Unsafe Consumption of APIs | 外部の API の応答を、検証せずに信用していないか。リダイレクトとサイズを制限しているか |

## 3. LLM アプリ：Top 10 for LLM Applications 2026（`LLM`）

2026 年版が現在のリリース（GitHub の README、2026-08-04）。**2025 年版（前の版）とは、番号と順序が違う。** 2025 年版の資料を引用しているときは、`LLM01:2025` と書いて区別する。

| ID | 名称 | 確かめる問い |
|---|---|---|
| LLM01:2026 | Prompt Injection | 信頼できない入力（ユーザー、Web、文書、ツールの出力）が、指示として働かないよう、扱いを分けているか |
| LLM02:2026 | Sensitive Information Disclosure | モデルの入力と出力に、機微な情報が入らないか。他の利用者の情報が混ざらないか |
| LLM03:2026 | Excessive Agency | モデルに与えた権限、道具、自律の範囲は、必要最小限か。取り消せない操作に、人の承認が挟まるか |
| LLM04:2026 | Supply Chain | モデル、データ、プラグイン、依存の出所を確かめているか |
| LLM05:2026 | Data and Model Poisoning | 学習、ファインチューニング、検索用のデータに、改ざんされた内容が入る経路はないか |
| LLM06:2026 | Unbounded Consumption | トークン、呼び出し回数、費用に、上限があるか |
| LLM07:2026 | Misinformation | 誤った出力を、そのまま事実として使う経路はないか。根拠の提示と、人の確認はあるか |
| LLM08:2026 | Hidden Context Exposure | システムの指示、隠した文脈に、秘密を置いていないか。漏れても困らない作りか |
| LLM09:2026 | Vector and Embedding Weaknesses | 検索の基盤（ベクトル、埋め込み）で、アクセス制御と、データの混在を防いでいるか |
| LLM10:2026 | Improper Output Handling | モデルの出力を、検証せずに、後段（HTML、SQL、コマンド、API）へ渡していないか |

## 4. エージェント：Top 10 for Agentic Applications 2026（`AGENT`）

2025-12-09 に発表。正式版か草案かの明示は、公式ページにない。ID は `ASI01`（年はつかない）。

| ID | 名称 | 確かめる問い |
|---|---|---|
| ASI01 | Agent Goal Hijack | 隠れた指示で、エージェントの目的が書き換わらないか |
| ASI02 | Tool Misuse and Exploitation | 道具の引数を検証し、悪用された呼び出しを制限しているか |
| ASI03 | Identity and Privilege Abuse | エージェントの権限は、タスクごとに絞られているか。認証情報を、使い回していないか |
| ASI04 | Agentic Supply Chain Vulnerabilities | 動的に読み込む部品（MCP サーバー、プラグイン、他のエージェント）の出所を、確かめているか |
| ASI05 | Unexpected Code Execution (RCE) | 自然言語の入力から、コードやコマンドが実行される経路は、隔離されているか |
| ASI06 | Memory & Context Poisoning | 記憶や文脈に、信頼できない内容が混入して、後の動作を変えないか |
| ASI07 | Insecure Inter-Agent Communication | エージェント間の通信の認証と、内容の検証は、あるか |
| ASI08 | Cascading Failures | 1 つの誤りや悪意ある入力が、連鎖して広がるのを、止める仕組みはあるか |
| ASI09 | Human-Agent Trust Exploitation | 人の承認を、形だけにしていないか。承認する内容が、見える形で示されるか |
| ASI10 | Rogue Agents | 逸脱したエージェントを、検知して止められるか。監視と停止の手段は、あるか |

## 5. 詳細の確認先：ASVS 5.0.0 の章（`ASVS`）

ASVS は、要件の数が多いため、このスキルは**章の対応だけ**を持つ。具体的な要件は、公式の資料を引く。ID の形式は `章.節.要件`（版つきなら `v5.0.0-1.2.5`）。レベル：L1（最低限）、L2（多くのアプリの目標。L1 と L2 の全要件）、L3（最高水準）。

| 章 | 名称 | 主に対応する観点 |
|---|---|---|
| V1 | Encoding and Sanitization | A05:2025 |
| V2 | Validation and Business Logic | A05:2025、A06:2025、API6:2023 |
| V3 | Web Frontend Security | A02:2025、A05:2025 |
| V4 | API and Web Service | API1:2023〜API10:2023 |
| V5 | File Handling | A05:2025、A01:2025 |
| V6 | Authentication | A07:2025、API2:2023 |
| V7 | Session Management | A07:2025 |
| V8 | Authorization | A01:2025、API1:2023、API3:2023、API5:2023 |
| V9 | Self-contained Tokens | A07:2025、A04:2025 |
| V10 | OAuth and OIDC | A07:2025、A01:2025 |
| V11 | Cryptography | A04:2025 |
| V12 | Secure Communication | A04:2025、A02:2025 |
| V13 | Configuration | A02:2025、A03:2025 |
| V14 | Data Protection | A04:2025、LLM02:2026 |
| V15 | Secure Coding and Architecture | A03:2025、A06:2025、A08:2025 |
| V16 | Security Logging and Error Handling | A09:2025、A10:2025 |
| V17 | WebRTC | （通話の機能を持つ場合のみ） |

## 6. 参照のみ（項目を転載しないもの）

| 資料 | 理由 | 見る場所 |
|---|---|---|
| MCP Top 10（ベータ） | 正式版ではなく、ライセンスの記載が、一次情報の中で矛盾している | https://owasp.org/www-project-mcp-top-10/ |
| Web Security Testing Guide（WSTG） 4.2 | 試験の手順書。診断の実施には、公式を参照する（5.0 は開発中で、章番号が変わる） | https://owasp.org/www-project-web-security-testing-guide/ |
| Cheat Sheet Series | 対策の詳細。指摘の「直し方」の参照先として使う | https://cheatsheetseries.owasp.org/ |

## 7. 版の確認（情報の鮮度）

| 資料 | このスキルが前提とする版 | 確認した日 | 確認の残り |
|---|---|---|---|
| Top 10（Web） | 2025（第 8 版） | 2026-12-07 | 最終版の公開日は未確認 |
| API Security Top 10 | 2023 | 2026-12-07 | 公開日は未確認。新しい版は見つからず |
| LLM Top 10 | 2026（2025 年版は前の版） | 2026-12-07 | genai.owasp.org の一覧ページは、2025 年版の見出しのまま |
| Agentic Applications Top 10 | 2026 | 2026-12-07 | 正式版かの明示なし |
| ASVS | 5.0.0 | 2026-12-07 | 章名は master ブランチで確認 |

**新しい版が出ていないかを、使う前に確かめる**（SKILL.md の手順 0）。この表は、確認した日の記録です。
