# Claude Code の拡張（スキル・プラグイン・運用術）と、Claude 関連の記事検証

> 原本：同じフォルダの `index.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 作成日：2026-10-17
- 対象：2026年8月〜4月に公開された Claude Code 関連の外部記事7本と動画1本。うち記事6本と動画1本は検証ノートあり、記事1本（Zenn Book）は未検証
- 方針：記事の主張をそのまま写さず、一次情報（リポジトリ、公式ドキュメント、レジストリ）で突き合わせ、裏が取れた点と取れなかった点を分けて記載する

## 1. 収録一覧

| # | 記事（出典ファイル。改名しない） | 著者・公開日 | 検証ノート | 検証日 |
| --- | --- | --- | --- | --- |
| 1 | I Tried Dozens of Claude Skills. These are the 5 Must-Haves!（出典ファイルは削除済み） | Infinity、2026-08-07 | <0823_claude-skills_verify.md> | 2026-08-23 |
| 2 | 10 Claude Code extensions, skills, and tools that can keep your token bill under $13 a day（出典ファイルは削除済み） | Nitin Gavhane、2026-08-21 | <1017_token-bill-under-13usd_verify.md> | 2026-10-17 |
| 3 | 9 Claude Code Plugins Every Developer Should Install in 2026（出典ファイルは削除済み） | Mohit Vaswani、2026年8月 | <1017_9-plugins_verify.md> | 2026-10-17 |
| 4 | Claude Code Best Practices: 12 Patterns Agentic Engineers Use（出典ファイルは削除済み） | huizhou92、2026-04-15 | <1017_12-patterns_verify.md> | 2026-10-17 |
| 5 | Claude Code本番運用ガイド — CI/CDに組み込む自律エージェント設計（Zenn Book）。要点整理・全文（HTML版あり） | はんぺん (hampen2929)、取得 2026-09-26 | **未作成**（unverified） | — |
| 6 | 動画「【全社総会】AIエージェント講座 後編｜Claude Code・Codexを使いこなす7つの道具」（YouTube、デジライズ） | チャエン、2026-10-10 | <1011_ai-agent-course-7tools_summary.md>（要約と検証） | 2026-10-11 |
| 7 | Medium「I tested 100+ Claude Skills. Only 7 survived.」（AI Engineering Simplified） | Divy Yadav、2026年 | <1013_seven-skills_deep-dive.md>（一次情報での深掘り） | 2026-10-13 |
| 8 | Medium「Becoming a Claude Architect (Even If Your Company Isn't a Partner)」（Dare To Be Better、Sep 29） | — | <1013_claude-architect_verify.md>（Anthropic の公式情報での検証。Claude の認定資格・パートナー制度） | 2026-10-13 |

- 記事1〜4の出典ファイルは、日本語の検証ノートにまとめたため削除した（2026-10-17）
- 記事5：Zenn Book の要点整理。要点整理は著者の主張の要約であり、一次情報での検証はしていない

## 2. 記事ごとの結論

| # | 題材 | 実在・コマンド | 事実・数値の主張 | 欠落 |
| --- | --- | --- | --- | --- |
| 1 | スキル5＋1本（grill-me、frontend-design、teach、ADHD、improve-codebase-architecture、caveman） | ほぼ正しい。6本のコマンドが解決する | 弱い。caveman の 65% は提供元自身の「正直な数字」と食い違う。ADHD は自己申告のベンチ | セキュリティ、コスト、自動発動の可否 |
| 2 | トークン削減の10項目（codesight、superpowers、cost-mode、rtk、Headroom、組み込み運用など） | 6件のリポジトリ／パッケージが実在し、コマンドも README と一致 | 弱い。「1日 $13」は Anthropic の平均値の借用で、積み上げの実測はない。削減率は自分の対象部分にしか効かない | 固定コスト、テレメトリ、フック／`curl \| sh` の自動実行リスク、名前衝突（rtk） |
| 3 | プラグイン9本 | 9本とも実在。公式マーケットに8本（claude-mem のみ個人マーケット） | 弱い。「5月にマーケットが出た」は誤り（機構は v2.0.12、お知らせは 2025-10-09）。claude-mem の star は古い。security-guidance、code-review、Chrome DevTools の説明が実体と違う | Opus 呼び出しの追加費用、常駐プロセス、外部送信（統計、CrUX、クエリ） |
| 4 | ベストプラクティス12パターン | リポジトリは実在（記事公開時は 69 Tips、現在は 83 件） | 中程度。核の引用（84%、`--bare` の10倍、200行、Gotchas）は裏が取れた。`<important if>`、`/btw`、`/loop`、ultrathink、「60行が最適」は公式と食い違う | セキュリティ、コスト、バージョン依存 |

## 3. 4本に共通する結論

1. **実在とコマンドは信頼できるが、数値と効能は弱い。** 4本とも、紹介物の実在とインストールコマンドはおおむね正しい。一方、削減率・効果の数値は、提供元の宣伝や自己申告、推定式に基づくものが多い。
2. **「導入すると得をする」側だけが書かれている。** 追加コスト（固定のトークン、Opus の追加呼び出し）、常駐・外部送信、フックによる任意コマンドの自動実行、名前衝突といった負の側面が、4本とも欠落していた。
3. **機能の細部は、公式ドキュメントを正とする。** 組み込み機能（`/compact`、`/clear`、`/context`、サブエージェント、モデル切替）の方向性は公式と整合するが、`/btw`、`/loop`、ultrathink、`/compact` のコストなど、細部に誤りがあった。バージョンで挙動が変わる点（`/loop` の期限、Task ツールの改名）にも注意が必要。
4. **記事の来歴は不明確。** 変換後のファイルに元 URL がなく、「GitHub #1」「Boris の意見」「Anthropic の記事」といった引用元を特定できないものがあった。
5. **最も安全な順序は「組み込み機能 → 公式マーケット → 外部ツール」。** 追加導入なしで効果が出るものから始める。

## 4. 統合した導入順序（4本の検証から）

| 順 | 取り組み | 条件・注意 | 根拠 |
| --- | --- | --- | --- |
| 1 | 組み込み機能と運用の見直し：`/usage` で現状を測る、`/clear` をタスク区切りで使う、CLAUDE.md を200行未満にし、ルールは `paths:` で分割する | 追加導入が不要。「1日 $13」を目標にする前に、自分の現状を測る | 記事2・4 |
| 2 | 権限の絞り込みと実行の隔離：`/permissions` の規則、`/sandbox`、読み取り専用エージェント、`context: fork` | `tools` の許可リストを明示。`excludedCommands` は最小にする | 記事4 |
| 3 | 副作用が小さく仕様が明確なプラグイン：LSP（使う言語1つ）、skill-creator、frontend-design、grill-me | 導入前に詳細画面の「Will install」と「Context cost」を確認する | 記事1・3 |
| 4 | 必要な場面に限定する公式プラグイン：security-guidance（Opus の追加費用を理解して個人環境から）、code-review（GitHub の PR を使うチームのみ）、Context7（外部にクエリが出る前提） | 社内コードの送信が許されない案件では無効化の設定を確認する | 記事3 |
| 5 | 出力の圧縮ツール：rtk、Headroom | `settings.json` の差分確認、前後比較（`rtk gain` と `/usage`）。Headroom は通信経路が変わるため、機密のない環境で検証する | 記事2 |
| 6 | 品質のためのワークフロー：Superpowers | 節約の根拠にはしない。小さな修正が多い保守案件では過剰になりうる | 記事2・3 |
| 7 | 常駐・外部連携を伴うもの：claude-mem、Chrome DevTools MCP | 機密を扱う案件では導入しない。専用プロファイルで使い、ログイン済みのアカウントを渡さない | 記事3 |
| 後回し | caveman、ADHD、`/loop`、ultrathink、`/btw` | 自分のワークロードで A/B を取ってから。無人実行は権限を絞ってから | 記事1・4 |

## 5. 導入前の共通チェック（外部スキル・プラグイン・フック）

AGENTS.md「外部スキルの取り扱い」に従い、次を確認する。

| 確認 | 内容 |
| --- | --- |
| 全文を読む | SKILL.md、フック定義、インストーラ（`curl \| sh` を含む）、MCP の起動コマンド |
| 何が走るか | フックで任意のシェルが実行されるか、常駐プロセスを起動するか、シェルの設定を書き換えるか |
| どこへ送るか | クエリ・コード・使用統計が外部へ出るか。停止する設定（環境変数、フラグ）はあるか |
| いくらかかるか | 固定のトークン、追加のモデル呼び出し（費用の出所）、サブエージェントによる増加 |
| 来歴 | 提供元、ライセンス、最終更新、公式マーケットにあるか。名前の衝突はないか |
| 効果の測定 | 導入前後に `/usage` 等で測る。効かなければ外す |
| 範囲 | まず個人環境・機密のない環境で試す。認証情報や本番アクセスのある環境では動かさない |

## 6. 検証で裏が取れなかった事項（集約）

各ノートの末尾に詳細がある。

| 区分 | 内容 |
| --- | --- |
| 記事の来歴 | 3本の元 URL（変換後のファイルに記載なし）。「GitHub Trending #1」「Boris Cherny の X 投稿本体」「Anthropic の『maximizing value』記事」の原典 |
| 数値の出所 | 「200k〜400k トークン／日」、superpowers の「9〜14% 減」、cost-mode の「30〜60%」、「effort を下げて出力 45% 減」、著者の体験談の数値（40分→18分 など） |
| 現行の挙動 | `/brainstorm` `/write-plan` `/execute-plan` が現行の superpowers で使えるか、`@marketplace` を省いた `/plugin install` が通るか |
| 実コードの安全性 | 各ツール・プラグインのコードは、取得も実行もしていない（README とマニフェストの確認にとどまる） |
| 実測 | 各プラグインの実トークン消費・待ち時間、claude-mem が外部へ送る具体的内容 |

## 7. 更新の手順

- 記事を追加するとき：出典を置く（改名しない）→ 検証ノートを `MMDD_<主題>_verify.md` で書く → 本ファイルの 1・2 章に1行ずつ足す
- 記事の状況は動く（star 数、版、マーケットの掲載）。引用するときは、検証日とセットで書く
