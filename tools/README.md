# tools — 補助の道具

| フォルダ | 内容 | 確認の状況 |
|---|---|---|
| [knowledge-search/](knowledge-search/README.md) | PDF／テキストを Markdown にして、全文とベクトルの索引を作り、MCP サーバーから引く検索基盤。評価用の質問集つき | サンプル（7 ファイル）で、全文、hash、本物の埋め込み（`multilingual-e5-small`）、MCP の stdio 接続、PDF の取り込みを確認（2026-12-06）。Claude Code からの接続は未確認。原本（`10_sources/`）、Markdown（`20_markdown/`）、索引（`30_index/`）は、収録していない |
| [scripts/](scripts/) | 索引、変換のスクリプト（md から html、pdf から md、など）。**`copy_check.py`：このリポジトリを別のフォルダにコピーして、README の手順どおりに動くかを確かめる** | `copy_check.py`：2026-12-06 に実行し、19 件がすべて期待どおり（下記）。それ以外は、個人のパスの記述を、整理していない |

### スクリプトの注意

- `md_to_html.py`：同じ名前の html を**上書き**します。
- `capture_shots.py`：macOS 専用です。
- `image_to_text.py`：画像を外部の API（Gemini）に送ります。環境変数 `GEMINI_API_KEY` が要ります。
- `html_to_md.py`：同じ名前の md を**上書き**します。
- `pdf_to_md.py`：既定の出力先は、元の PDF と同じ場所です（`-o` で変えられます）。変換後に元の PDF を消すと、取り戻せません。

### コピー試験（`scripts/copy_check.py`）

別のフォルダにコピーして、[skills/README.md](../skills/README.md) の手順（`skills/<名前>/` を `.claude/skills/` に置く）どおりに動くかを、自動で確かめます。元のフォルダは、読むだけです。

```bash
python3 tools/scripts/copy_check.py              # 標準ライブラリだけ
python3 tools/scripts/copy_check.py --with-npm   # React 版と単体試験も（npm install が要る）
```

| 確認 | 内容 |
|---|---|
| スキルの検査（9 件） | 別のプロジェクトの `.claude/skills/` に置き、通しの例に、`check.py` を当てる。期待は、指摘 0 件（`safe-aws-operation` は、許可アカウント未指定で、使い方の誤り 2） |
| 検索基盤（3 件） | 標準ライブラリだけで、索引の作成、検索、評価（サンプル 12 問） |
| 構成（2 件） | スキル 14 本の SKILL.md と README.md、エージェント 8 種の frontmatter。md と html の相対リンク（約 900 本）の切れ |
| npm（5 件、`--with-npm`） | `05_react` のテスト 7 件とビルド、`09_autotest` の vitest（56 件通過、既知の食い違い 5） |

**このコピー試験で見つけて、直したもの（2026-12-06）**

| 見つけたこと | 直したこと |
|---|---|
| `traceability-check` を、`05_react` のフォルダごと渡すと、`vite.config.js` が「要件の記録がない」（E5）と指摘される。元の確認では、`src/` を渡していたため、気づかなかった | 設定ファイル（`*.config.*`）、`dist`、`node_modules` を、数えないようにした |
| `deck-review --layout` が、既存の検査（slide-html、pptx-build）を、`git rev-parse` で見つけたルートから探すため、git の外では動かず、別の場所から起動すると失敗した | 隣のスキル（同じ `skills/` の下）から探すようにした（git の有無、起動する場所に依らない） |
| `playbook/ai-dev/claude-code-15commands/index.html` が、リポジトリにない画像（`commands.png`）を指していた | 図の代わりに、図の内容の説明文を出すようにした（md と同じ） |
| `agents/mock-builder.md` が、この骨格にない `scripts/build_all.sh` を実行してよいと書いていた | 「モックに、版を組み立てるスクリプトがあるときだけ。この骨格の例には、ない」と書き足した |

**確認できていないこと**

- 実際の git リポジトリとして GitHub に置いたときの見え方（図、表、リンク）
- Windows、Linux での動作（macOS で確認した。`slide-html` の `embed_image.py` は macOS の `sips` を使う）
- `pptx-build` のテンプレートは、含めていない（テンプレートなしで、2 枚の spec から作り、`check.py` を通すことは確認した）
- リンクの確認は、相対リンクだけ（外部の URL が生きているかは見ていない）
