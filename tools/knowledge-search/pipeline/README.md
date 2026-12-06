# pipeline — ナレッジ基盤のスクリプト

原本の取り込みから、索引の作成、検索、評価までのスクリプトです。全文検索だけなら Python 標準ライブラリで動きます。
PDF の取り込みには `pdfplumber`、意味検索には `sentence-transformers` が必要です（仮想環境に入れます）。

```bash
# 全文検索と hash 埋め込みだけなら、インストールは不要（Python 3.x の標準ライブラリ。SQLite の FTS5 trigram を使う）
python3 -m venv .venv                          # PDF・意味検索・MCP を使うときだけ。.venv は Git 管理外
.venv/bin/pip install -r pipeline/requirements.txt
```

以降の例の `python3` は、PDF 取り込みと意味検索を使うときは `.venv/bin/python` に読み替えてください
（PDF の変換は、この骨格の `../scripts/pdf_to_md.py` を、`ingest.py` が `sys.executable` で呼びます。`.venv/bin/python` で `ingest.py` を実行すれば、`.venv` の `pdfplumber` が使われます）。

```
ingest.py ──→ (人が整える) ──→ build_index.py ──→ search.py ──→ eval_search.py
 ① 取り込み       ② 整形         ③ 索引            ④ 検索         ⑥ 評価
```

| ファイル | 役割 |
|---|---|
| `ingest.py` | 原本を `10_sources/` に保管し、`20_markdown/_inbox/` に front matter 付きの下書きを作る |
| `build_index.py` | 索引の対象（`index_scope.txt`）を読み、`30_index/knowledge.sqlite` を作る。差分更新に対応 |
| `search.py` | 全文／意味／ハイブリッド検索。`search()` 関数は MCP サーバーから import して使う想定 |
| `eval_search.py` | 評価問題（既定 `40_eval/questions_sample.tsv`、`-q` で指定）で方式を比較し、Recall@3 と MRR を出す |
| `common.py` | パス、索引対象の解決、front matter の解析、チャンク分割（共通処理） |
| `embedders.py` | 埋め込みの差し替え口（`none`／`hash`／`st:<モデル名>`） |

## 使い方

以下は、このフォルダ（`tools/knowledge-search/`）で実行する例です。別の場所からは、パスを `tools/knowledge-search/pipeline/…` に読み替えてください。

```bash
# ① 取り込み（取得日は既定で今日）
python3 pipeline/ingest.py 資料.pdf --source https://…
python3 pipeline/ingest.py xxx.corrected.txt --source https://youtu.be/…

# ② _inbox/ の下書きを確認し、tags・status を直して 20_markdown/<連番>_<テーマ>/ へ移す

# ③ 索引を作る
python3 pipeline/build_index.py                            # 全文検索のみ
python3 pipeline/build_index.py --embedder st:BAAI/bge-m3  # ベクトルも作る

# ④ 検索
python3 pipeline/search.py "フォルダ階層" -k 5
python3 pipeline/search.py "索引を作り直す方法" -m hybrid --status verified

# ⑥ 評価
python3 pipeline/eval_search.py -v                                  # 既定: 40_eval/questions_sample.tsv
python3 pipeline/eval_search.py -q 40_eval/questions_sample.tsv -v  # 問題ファイルを指定（サンプル用）
```

場所は環境変数で変えられます（既定は、どちらもこのフォルダ自身）。

| 環境変数 | 意味 |
|---|---|
| `KNOWLEDGE_HOME` | 検索基盤のフォルダ。`index_scope.txt`、`30_index/`、`40_eval/` などの置き場 |
| `KNOWLEDGE_ROOT` | 索引対象を探す起点。`index_scope.txt` のパターンと、索引に載るパスは、この起点からの相対パス |
| `PDF_TO_MD` | PDF 変換スクリプト（`pdf_to_md.py`）のパス。既定は、この骨格の `tools/scripts/pdf_to_md.py` |

## 仕様の要点

- **チャンク**: 見出し単位に分け、最大 700 文字・重なり 80 文字。表とコードブロックは途中で切らない。各チャンクの先頭に「タイトル > 見出しの道筋」を付けて検索対象にする
- **全文検索**: SQLite FTS5 の trigram。**3文字未満の語は索引に乗らない**ため、`LIKE` による部分一致で補う。空白区切りの語は AND、足りなければ質問文の3文字片の OR（bm25 順）で補う
- **ベクトル**: BLOB で同じ DB に保存し、総当たりで cosine 類似度を計算する（数千チャンクまでは実用。増えたら sqlite-vec などを検討）
- **ハイブリッド**: 全文と意味の順位を RRF（k=60）で融合し、ファイル単位にまとめる。`status: verified` は 1.1 倍
- **差分更新**: ファイルのハッシュで変更を検知し、変わったファイルだけ作り直す。チャンク設定または埋め込みモデルが変わったら全体を作り直す
- **対象外**: `_inbox/`、`_images/`、`10_sources/`、`30_index/`（`index_scope.txt` と `WALK_SKIP` で制御）

## 公開リポジトリでの注意

- 原本・利用者の資料・索引は収録していません。同梱は、架空のサンプル（`../sample/20_markdown/`）と、その評価問題（`../40_eval/questions_sample.tsv`）です
- PDF の取り込みは、`pdfplumber` が必要です。変換スクリプトは、この骨格の `tools/scripts/pdf_to_md.py` が既定です（環境変数 `PDF_TO_MD` で変えられる）
- パスを決め打ちにしていません。基盤のフォルダと起点は、既定でこのフォルダ自身です（上の環境変数）

## 動作確認の状況

### この骨格の構成での確認（2026-12-06）

Python 3.14.10 で、`tools/knowledge-search/` を作業用の一時フォルダに複製して実行した。全文検索と hash は標準ライブラリのみ。PDF、意味検索、MCP は、仮想環境（`mcp` 2.3.0、`pdfplumber` 0.11.11、`sentence-transformers` 6.3.0）で確認した。

| 項目 | 状況 |
|---|---|
| 索引作成（全文のみ） | 確認済み（7 ファイル・28 チャンク） |
| 索引作成（`--embedder hash`） | 確認済み（ベクトル 28）。標準ライブラリだけで動く。**意味検索ではない** |
| 検索（`search.py`）／評価（`eval_search.py -q …`） | 確認済み |
| `KNOWLEDGE_HOME`／`KNOWLEDGE_ROOT` による場所の切り替え | 確認済み（一時フォルダに出力） |
| テキストの取り込み | 確認済み（一時フォルダ） |
| PDF の取り込み | 確認済み（1 ページのサンプル PDF。部首の文字の不具合を直した。変換品質の限界は、[../README.md](../README.md)） |
| 意味検索（`st:intfloat/multilingual-e5-small`） | 確認済み（索引作成、評価、MCP 経由の検索） |
| MCP サーバー（`server.py`） | 確認済み（stdio、4 ツール、`read` のパス制限）。Claude Code からの接続は未確認 |
| 大規模データ | 未確認 |

評価結果（サンプル 12 問、ファイル単位。語を含む質問 6、言い換え 5、複数ファイル 1）:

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

- 外れた問題（keyword）: S007、S009（どちらも言い換え）
- **限界**: サンプルは 7 ファイル・28 チャンク、質問は 12 問と小さい。1 問で Recall@3 が 0.08 動く。数値は傾向とは言えない。hash の高い値は、文字の重なりによる可能性がある

### 作者の環境での確認（2026-10-11）

次は、作者の環境（79 ファイル・1,355 チャンクの実資料、30 問）での結果で、この骨格では再現していない。

| 項目 | 状況 |
|---|---|
| 索引作成（全文）／差分更新／検索／評価 | 確認済み |
| テキストの取り込み | 確認済み |
| PDF の取り込み | 確認済み（42 ページの PDF を変換し、`_inbox/` に front matter 付きで出力。図は `_images/` に抽出） |
| 意味検索（`st:intfloat/multilingual-e5-small`） | 確認済み（1,355 チャンクのベクトル化に約 1 分、CPU のみ） |
| 他のモデル（bge-m3 など） | 未比較 |

| 方式 | Recall@3 | MRR | 備考 |
|---|---|---|---|
| keyword（全文） | 0.70 | 0.543 | 語を含む質問は 1.00、**言い換えは 0.25** |
| semantic（e5-small） | 0.93 | 0.847 | 言い換えが 0.92 に改善 |
| hybrid（全文 AND + 意味、RRF） | 0.93 | 0.831 | 語を含む質問は MRR 0.962 |

- 問題の内訳: 語を含む 13 問、言い換え 12 問、複数ファイル 5 問。**問題数が少なく、差は参考値**
- ハイブリッドが意味検索単独を上回らなかった。この問題セットでは、全文検索の追加効果は見えない
- 当初のハイブリッドは、全文側に「3文字片の OR」の曖昧補完を含めており、言い換えで Recall@3 が 0.87 に落ちた。補完は keyword モードだけに限定して解消した
- 外れた問題: Q024、Q030

## 注意

- 3文字未満の語は、全文検索の索引では引けない（`search.py` が `LIKE` で補う）。短い語が多い質問では精度が落ちうる
- 日本語の意味検索の精度は、埋め込みモデルに大きく依存する。導入時に必ず評価問題で比べる
- 埋め込みモデルは、初回の実行で取得します（`BAAI/bge-m3` は約 470MB。ネットワークとディスクの容量が要ります）
- `30_index/` は生成物。壊れたら消して `build_index.py` を実行すればよい
