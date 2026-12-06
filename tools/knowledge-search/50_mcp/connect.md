# Claude から knowledge MCP サーバーに接続する方法

[50_mcp/README.md](README.md) のサーバー（`knowledge`）を、Claude から使うまでの手順です。
サーバーは stdio 方式で、Claude Code（またはデスクトップアプリ）が必要なときに子プロセスとして起動します。常駐させる必要はありません。

## 0. 前提（初回のみ）

```bash
cd <このリポジトリの絶対パス>/tools/knowledge-search
python3 -m venv .venv
.venv/bin/pip install -r pipeline/requirements.txt
.venv/bin/python pipeline/build_index.py --embedder st:intfloat/multilingual-e5-small
```

- 最後のコマンドで索引を作り、埋め込みモデルを取得する（初回は、モデル（約 470 MB）の取得で約 1 分）。モデルを使わない（全文検索だけ）なら、`--embedder` を付けない
- **モデルを先に取得しておくこと。** サーバーは外部に問い合わせない設定（`HF_HUB_OFFLINE=1`）のため、未取得だと意味検索が使えない
- 索引は `tools/knowledge-search/30_index/` にできる（Git 管理外）
- `.venv` は、この `tools/knowledge-search/` の中に作る（Git 管理外。`.gitignore` に入れてある）

## 1. Claude Code（CLI／デスクトップアプリの Code タブ）— 推奨

この骨格には `.mcp.json` を含めていません。自分のプロジェクトに置くときは、リポジトリ直下に次の内容で作ります（相対パスなので、**そのフォルダで** Claude Code を起動する前提）。

```json
{
  "mcpServers": {
    "knowledge": {
      "command": "tools/knowledge-search/.venv/bin/python",
      "args": ["tools/knowledge-search/50_mcp/server.py"]
    }
  }
}
```

| 手順 | 操作 |
|---|---|
| 1 | **`.mcp.json` を置いたフォルダで** Claude Code を起動する（相対パスのため、別のフォルダでは見つからない） |
| 2 | 初回に、プロジェクト共有の MCP サーバーの**承認**を求められる。内容（`tools/knowledge-search/.venv/bin/python tools/knowledge-search/50_mcp/server.py`）を確認して許可する |
| 3 | 状態を確認する（下記） |
| 4 | 質問する。例:「ナレッジを検索して、返品の期限を教えて。出典のパスも示して」 |

状態の確認:

```bash
claude mcp list          # knowledge の行が ✓ Connected なら接続できている
claude mcp get knowledge # 設定とスコープ、状態を表示
```

- 承認前は「⏸ Pending approval」と表示される（作者の環境で、この状態まで確認した）
- 承認の選択をやり直すには `claude mcp reset-project-choices`
- 会話中に使えるツール名は `mcp__knowledge__search`、`mcp__knowledge__read`、`mcp__knowledge__list_docs`、`mcp__knowledge__index_info`

### ツールの許可（毎回の確認を省く）

既定では、ツールの初回呼び出しごとに確認が出ます。4ツールとも読み取り専用なので、許可しても影響は小さいです。
許可するなら `.claude/settings.json`（チーム共有）または `.claude/settings.local.json`（自分だけ）に書きます。

```json
{
  "permissions": {
    "allow": [
      "mcp__knowledge__search",
      "mcp__knowledge__read",
      "mcp__knowledge__list_docs",
      "mcp__knowledge__index_info"
    ]
  }
}
```

この設定は共有の挙動を変えるため、本リポジトリでは**まだ入れていません**。必要に応じて追加してください。

## 2. どのフォルダからでも使う（ユーザースコープ）

`.mcp.json` は、このリポジトリを開いたときだけ有効です。他のプロジェクトからも使うなら、**絶対パス**で登録します。

```bash
claude mcp add knowledge --scope user -- \
  <このリポジトリの絶対パス>/tools/knowledge-search/.venv/bin/python \
  <このリポジトリの絶対パス>/tools/knowledge-search/50_mcp/server.py
```

- `--scope` は `local`（既定。このプロジェクトの自分用）／`user`（自分の全プロジェクト）／`project`（`.mcp.json`、チーム共有）
- 削除は `claude mcp remove knowledge --scope user`
- ユーザースコープは自分の設定ファイルに保存される。パスは自分の環境固有になる
- 同じ名前をプロジェクトとユーザーの両方に登録すると衝突するため、どちらかにする

## 3. Claude Desktop（チャットアプリ）— 未検証

設定ファイル `~/Library/Application Support/Claude/claude_desktop_config.json` に、**絶対パス**で追加します。
アプリの作業ディレクトリが不定なため、相対パスは使えません。

```json
{
  "mcpServers": {
    "knowledge": {
      "command": "<このリポジトリの絶対パス>/tools/knowledge-search/.venv/bin/python",
      "args": ["<このリポジトリの絶対パス>/tools/knowledge-search/50_mcp/server.py"]
    }
  }
}
```

保存後にアプリを再起動します。**この方法は本環境で試していません。** 手順は一般的な仕様に基づくもので、画面の表記は版によって異なる場合があります。

## 4. 接続できないとき

| 症状 | 原因と対処 |
|---|---|
| `Pending approval` のまま | Claude Code を起動して承認する。承認の選択をやり直すなら `claude mcp reset-project-choices` |
| `Failed to connect`／ツールが出ない | `.mcp.json` のあるフォルダで起動しているか確認。`.venv` が無い、または `mcp` が未導入（`tools/knowledge-search/` で `.venv/bin/pip install -r pipeline/requirements.txt`）。相対パスが合わなければ絶対パスに変える |
| `search` が「索引がありません」と返す | `build_index.py` を実行して索引を作る |
| 意味検索が使えない、モデルの読み込みエラー | 埋め込みモデルが未取得。`build_index.py --embedder st:intfloat/multilingual-e5-small` を先に実行する（取得時だけネットワークが必要） |
| 結果が古い、追加した資料が出ない | `index_info` で `up_to_date` を確認し、`false` なら `build_index.py` を再実行（差分更新） |
| 初回の `search` が遅い | 埋め込みモデルの読み込みに数秒かかる。以降は同じプロセス内で使い回す |
| ツールの確認が毎回出る | 上記「ツールの許可」を設定する |

サーバーを単体で起動して確認することもできます（stdio で待機するだけで、画面には何も出ません。Ctrl+C で終了）。

```bash
# tools/knowledge-search/ で実行する
.venv/bin/python 50_mcp/server.py
```

## 5. 使い方のコツ

- **質問は自然な文章でよい。** 意味検索があるため、語を含まない言い換えでも引ける（作者の環境の評価では、言い換えの Recall@3 が全文 0.25 → 意味 0.92。この骨格のサンプルでは、全文 0.60 → 意味 0.80（`multilingual-e5-small`）。サンプルが小さく、傾向とは言えない）
- **根拠を求める。**「出典のパスも示して」と添える。結果には必ず `path` が付く
- **絞り込む。** 範囲が分かっていれば「`sample/20_markdown/` の中で」のように指示すると、`path_prefix` で絞れる。確認済みの情報だけなら「verified のみ」
- **長い文書は続きを読む。** `read` は範囲指定で返す。続きが必要なら `offset` を進めるよう指示する
- **古い索引に注意。** 資料を更新した直後は、先に `build_index.py` を実行する

## 6. 試し方

接続後、Claude Code の会話で次のように聞いて、ツールが呼ばれることを確認します。

1. 「ナレッジの索引の状態を教えて」→ `index_info` が呼ばれ、ファイル数や `up_to_date` が返る
2. 「ナレッジを検索して、返品の対象期間を教えて。出典のパスも示して」→ `search`、必要に応じて `read` が呼ばれ、パス付きで回答される
3. 「`sample/20_markdown/` にどんな資料がある？」→ `list_docs` が呼ばれる

## 7. 動作確認の状況

### この骨格の構成（2026-12-06）

Python 3.14.10 の仮想環境（`mcp` 2.3.0、`pdfplumber` 0.11.11、`sentence-transformers` 6.3.0）で確認した。仮想環境と索引は、作業用の一時フォルダで、リポジトリには入れていない。

| 項目 | 状況 |
|---|---|
| MCP クライアント（Python SDK）から、stdio で `server.py` を起動して接続 | **確認済み**。プロトコル 2025-11-25、サーバー名 `knowledge` |
| 4 つのツール（`search`、`read`、`list_docs`、`index_info`） | **確認済み**。すべて読み取り専用の注釈（`readOnlyHint`）つき |
| `search`（全文、ハイブリッド、意味） | **確認済み**。言い換えの質問「いつまでなら商品を返せますか」で、意味検索が `10_return_policy.md` を 1 位にした（全文検索では出なかった） |
| `read` のパス制限 | **確認済み**。`../../../../etc/hosts`、`index_scope.txt`（索引対象外）、`sample/20_markdown/../../index_scope.txt` を拒否 |
| 埋め込みモデル（`st:intfloat/multilingual-e5-small`）の索引作成と、MCP 経由の検索 | **確認済み**（`index_info` が `st:intfloat/multilingual-e5-small` を返す） |
| Claude Code の会話からのツール呼び出し | **未確認**。この環境では、利用者の設定（`.mcp.json` の承認、`claude mcp add`）を変えていないため |
| ユーザースコープ（`claude mcp add --scope user`）での登録 | 未確認 |
| Claude Desktop（チャットアプリ）からの接続 | **未確認** |

### 作者の環境（2026-10-11）

| 項目 | 状況 |
|---|---|
| MCP クライアント（Python SDK）から stdio で接続し、4ツールを呼ぶ | 確認済み |
| `claude mcp list`／`get` で `.mcp.json` の登録を認識する | 確認済み（「承認待ち」まで） |
| 承認後の接続 | 確認済み（利用者の Claude Code で `knowledge` が「接続済み」と表示） |
| Claude Code の会話からツールが呼ばれ、出典付きで回答される | 未確認（接続までは確認） |
