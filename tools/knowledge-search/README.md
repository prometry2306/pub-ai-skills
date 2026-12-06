# knowledge-search — 検索用ナレッジ基盤（PDF／テキスト → Markdown → 索引 → MCP）

PDF・テキスト・動画の文字起こしを Markdown に統一し、全文検索とベクトル検索の索引を作り、
MCP サーバー経由でエージェントから引けるようにするための置き場です。
設計の考え方は [50_mcp/1011_mcp-knowledge-setup.md](50_mcp/1011_mcp-knowledge-setup.md) を参照してください。

> このフォルダ（`tools/knowledge-search/`）が検索基盤の置き場です。索引にする資料は、同梱のサンプル（`sample/20_markdown/`）と、
> 利用者が `20_markdown/` に置く自分の資料です。リポジトリの `playbook/` を索引に含めることもできます（下の「索引の対象」）。

## パイプラインとフォルダ

```
① 原本                ② 索引用 Markdown          ③ 索引（生成物）           ④ 評価
10_sources/     →    20_markdown/         →    30_index/           ←   40_eval/
 ├ pdf/                ├ _inbox/                 ├ knowledge.sqlite       questions_sample.tsv
 └ text/               └ <連番>_<テーマ>/         ├ manifest.json
   （書き換えない）       （front matter 付き）      └ models/（埋め込みモデルの置き場）
                                                       │
                                                       ▼
                                                 ⑤ MCP サーバー（50_mcp/）
```

| フォルダ | 役割 | Git | 書き換え |
|---|---|---|---|
| `10_sources/` | 原本の PDF とテキスト | 管理する | しない（改名もしない） |
| `20_markdown/` | 索引の元になる Markdown（利用者が置く）。同梱のサンプルは `sample/20_markdown/` | 管理する | する（内容が育つ） |
| `30_index/` | 全文・ベクトル索引、manifest | **管理しない**（生成物。このフォルダの `.gitignore` に入れてある） | 再生成で上書き |
| [`40_eval/`](40_eval/README.md) | 検索の評価問題（質問と正解） | 管理する | 追記していく |
| [`pipeline/`](pipeline/README.md) | 取り込み・索引・検索・評価のスクリプト | 管理する | 随時 |
| [`50_mcp/`](50_mcp/README.md) | MCP サーバー（読み取り専用の検索・閲覧） | 管理する | 随時 |

## 索引の対象

何を索引に入れるかは [`index_scope.txt`](index_scope.txt) で決めます（`+` で含める、`-` で除外）。パターンは起点からの相対パスです。

- 既定の起点は**このフォルダ自身**です（環境変数 `KNOWLEDGE_ROOT` で変えられる）。検索基盤のフォルダ（`30_index/` などの置き場）も、既定はこのフォルダです（`KNOWLEDGE_HOME`）
- 既定の対象は、**同梱のサンプル `sample/20_markdown/` だけ**です（架空の返品・交換の受付を題材にした 7 本）
- 自分の資料を `20_markdown/` に置くときは、`index_scope.txt` のコメント行を有効にする
- `playbook/` も含めるときは、`KNOWLEDGE_ROOT` にリポジトリのルートを指定し、`index_scope.txt` のコメントの指示に従ってパターンを直す
- `repos/`、`10_sources/`、`30_index/`、`_images/`、`_inbox/`（未整形）は対象外

## 資料を追加する流れ

1. 原本を `10_sources/` に置く（PDF は `pdf/YYMMDD/`、テキスト・字幕は `text/YYMMDD/`）。名前は取得時のまま
2. 取り込む（このフォルダで実行）: `python3 pipeline/ingest.py <ファイル> --source <URL>`
   - PDF は `10_sources/pdf/` に保管して Markdown 化、テキストは `10_sources/text/` に保管して下書きを作り、どちらも `_inbox/` に出す
   - 動画は、先に文字起こし（この骨格には、その道具を含めない）をして、`.corrected.txt` などの文字起こしのテキストを渡す
3. front matter を付け、内容を確認して、`20_markdown/<連番>_<テーマ>/` へ移す
4. 索引を作る: `python3 pipeline/build_index.py`（差分更新）
5. 追加した資料で答えられるはずの質問を 自分用の問題ファイル（例: `40_eval/questions.tsv`。同梱はしていない）に足し、`python3 pipeline/eval_search.py -q 40_eval/questions.tsv` で測る

## 命名規則（まとめ）

| 対象 | 規則 | 例 |
|---|---|---|
| 原本 | 取得時のファイル名のまま。`YYMMDD/`（取得日）の下に置く | `10_sources/pdf/YYMMDD/xxx.pdf` |
| 索引用 Markdown | `20_markdown/<連番2桁>_<テーマ>/<スラッグ>.md` | `20_markdown/10_ai-agent/course-7tools.md` |
| 図表 | Markdown と同じ階層の `<スラッグ>_images/` | `course-7tools_images/` |
| 索引ファイル | `30_index/` の固定名。バージョンは manifest に書く | `knowledge.sqlite` |

## 公開リポジトリでの注意

- `10_sources/`（原本）と `20_markdown/`（利用者の資料）は収録していません。自分の資料を置いて、`pipeline/` で作ってください
- 同梱の `sample/20_markdown/` は、動作確認用の**架空の資料**です。実在の会社・案件とは関係ありません
- `30_index/`（索引）は生成物で、`.gitignore` に入れてあります。`build_index.py` で作り直せます
- `pipeline/` のスクリプトは、場所を決め打ちにしていません。既定ではこのフォルダ自身を基盤・起点とし、環境変数 `KNOWLEDGE_HOME`／`KNOWLEDGE_ROOT` で変えられます
- 同梱の評価問題は、サンプル用の `40_eval/questions_sample.tsv` だけです。自分の資料用の問題ファイルは、各自で作ります
- `50_mcp/1011_mcp-knowledge-setup.md` は、設計の考え方をまとめたもので、実装の手順書ではありません。実装と使い方は、`50_mcp/README.md` と `connect.md` を参照してください

## 動作確認の状況

### この骨格の構成での確認（2026-12-06）

この骨格のフォルダ自身（`tools/knowledge-search/`）で、Python 3.14.10（標準ライブラリのみ。SQLite 3.54.1）を使って実行した。
この節の確認は、pip install、仮想環境、モデルのダウンロードを使わない範囲（全文検索と hash）。仮想環境を使った確認は、次の「実接続の確認」。

```bash
cd tools/knowledge-search
python3 pipeline/build_index.py                                          # 全文検索のみ
python3 pipeline/search.py "返送料 負担" -k 3
python3 pipeline/eval_search.py -q 40_eval/questions_sample.tsv -v       # 全文検索（ベクトルが無いので keyword のみ）
python3 pipeline/build_index.py --embedder hash --rebuild                # 疑似ベクトル（標準ライブラリのみ）
python3 pipeline/eval_search.py -q 40_eval/questions_sample.tsv -v       # keyword / semantic / hybrid
```

| 項目 | 結果 |
|---|---|
| 索引（全文のみ） | 7 ファイル・28 チャンク・ベクトル 0。標準ライブラリだけで作成できた |
| 索引（`--embedder hash`） | 7 ファイル・28 チャンク・ベクトル 28。標準ライブラリだけで作成できた |
| 検索（`search.py`） | 全文検索で、出典パスと見出しつきの結果が返ることを確認 |
| 起点の切り替え | `KNOWLEDGE_HOME` に別のフォルダ、`KNOWLEDGE_ROOT` にリポジトリのルートを指定し、`playbook/standards/31_ai_risk/` とサンプルの 13 ファイルを索引にできることを確認（一時フォルダに出力） |
| テキストの取り込み（`ingest.py`） | 一時フォルダで、原本の保管と `_inbox/` への下書きの作成を確認 |

評価結果（`40_eval/questions_sample.tsv`、12 問、ファイル単位。語を含む質問 6、言い換え 5、複数ファイル 1）:

| 方式 | Recall@3 | MRR | 言い換え 5 問の Recall@3 / MRR | 備考 |
|---|---|---|---|---|
| keyword（全文） | 0.83 | 0.750 | 0.60 / 0.500 | 語を含む質問（6 問）は Recall@3 1.00 / MRR 0.917 |
| semantic（hash） | 1.00 | 0.806 | — | 疑似ベクトル（文字の n-gram）。意味検索ではない |
| hybrid（全文 AND + hash） | 1.00 | 0.903 | — | 同上 |
| **semantic（`multilingual-e5-small`）** | 0.83 | 0.819 | 0.80 / 0.850 | 本物の埋め込み。外れは S005（4 位）、S009（4 位）。Cover@5 は 1.00 |
| **hybrid（全文 AND + `multilingual-e5-small`）** | 0.92 | 0.938 | 0.80 / 0.850 | 外れは S009（4 位）だけ |

- **hash の「1.00」は、本物の埋め込みでは再現しなかった。** hash は文字の重なりを拾うだけで、小さなサンプルでは数値が高く出ていた（上の「疑似ベクトル」の注意のとおり）。意味検索の数値は、本物のモデルの行を見る
- 言い換えの質問では、全文 0.60 に対して、意味検索 0.80。本物の埋め込みが、全文の取りこぼし（S007「いつまでなら商品を返せますか」が圏外）を拾った
- 12 問で、1 問が Recall@3 の 0.08 に当たる。**傾向とは言えない**

- 外れた問題（keyword）: S007「いつまでなら商品を返せますか」、S009「判断に迷う問い合わせを上の人に回すタイミング」（どちらも言い換え。正解のファイルが上位 10 件にも入らなかった）
- semantic（hash）と hybrid（hash）は、`hash` が文字の重なりを拾うだけの仕組みで、**意味を捉えた結果ではない**。数値が高く出ていたことは、下の「実接続の確認」で、本物のモデルと比べて確かめた

### 実接続の確認（2026-12-06、仮想環境を使用）

標準ライブラリだけでは確認できなかった 3 つを、Python 3.14.10 の仮想環境（作業用の一時フォルダ。`mcp` 2.3.0、`pdfplumber` 0.11.11、`sentence-transformers` 6.3.0）で確認した。

| 項目 | 結果 |
|---|---|
| MCP サーバー | MCP クライアント（Python SDK）から stdio で起動して接続。4 つのツール（読み取り専用の注釈つき）の呼び出し、`read` のパス制限（`../`、索引対象外のパスを拒否）を確認。詳細は [`50_mcp/connect.md`](50_mcp/connect.md) の「動作確認の状況」 |
| 埋め込みモデル（`st:intfloat/multilingual-e5-small`、約 470 MB） | 索引作成（7 ファイル・28 チャンク・ベクトル 28、約 49 秒）、評価（上の表）、MCP 経由の検索まで確認。**hash の 1.00 は再現しなかった** |
| PDF の取り込み | サンプルの 1 本（`10_return_policy.md` を、Chrome で PDF にしたもの）を `ingest.py` で取り込み、原本の保管、`_inbox/` への下書き（front matter つき）、索引への追加、検索まで確認。**不具合を 1 件見つけて直した（下記）** |

PDF の取り込みで見つけた不具合：Chrome の「PDF として保存」で作った PDF は、「日」「用」「文」などを、部首の文字（康熙部首。見た目は同じ別の文字）で持っていた。取り込むと、本文の 18 文字が別の文字になり、「到着日から 14 日以内」で検索しても、その資料が **上位 10 件にも出なかった**。`tools/scripts/pdf_to_md.py` に、その範囲の文字だけを通常の漢字に直す処理（`fix_radicals`）を足したところ、同じ検索で 1 位に出た。あわせて、`ingest.py` の `pdf_to_md.py` の既定の場所を、この骨格の `tools/scripts/pdf_to_md.py` にした（以前は、骨格に無い場所を指していて、環境変数の指定が要った）。

### 未確認

- **Claude Code、Claude Desktop からの接続**：利用者の設定（`.mcp.json` の承認、`claude mcp add`）を変えないため、この環境では行っていない
- **PDF の変換品質**：確認した PDF は 1 ページの単純なもの。変換の結果、**文書の題名が見出しにならず、本文の一行になった**。箇条書きの行頭の記号が落ち、行が連結した（「使用済みの消耗品…」と「受注生産の…」が 1 行になる）。スキャン PDF（画像のみ）は、対象外。図表が多い PDF は未確認
- **bge-m3 など、他のモデルとの比較**：未実施
- 大規模データ（数千チャンク以上）：未確認（確認したのは 28 チャンクと、13 ファイル・65 チャンク）

### 限界

- サンプルは 7 ファイル・28 チャンクと小さく、質問も 12 問。**数値は傾向とは言えない**（1 問の違いで Recall@3 が 0.08 動く）
- 質問は、サンプルを書いた人が作った。言い換えの質問でも、資料と文字が重なる部分があり、実際の利用より易しい可能性がある
- 評価の正解は、人が読んで決めたが、第三者の確認は受けていない

### 作者の環境での確認（2026-10-11）

次の数値は、作者の環境（約 80 ファイル・1,355 チャンクの実資料、30 問）での結果で、この骨格の資料では再現していない。
詳細は [`pipeline/README.md`](pipeline/README.md) と [`50_mcp/README.md`](50_mcp/README.md) に残してある。

- 全文／意味（`st:intfloat/multilingual-e5-small`）／ハイブリッドの比較、PDF の取り込み、MCP クライアント（Python SDK）からの stdio 接続を確認した
- Claude Code からの実接続は、作者の環境でも未確認だった
