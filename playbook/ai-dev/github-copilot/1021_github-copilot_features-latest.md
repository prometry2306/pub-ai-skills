# GitHub Copilot でできること（2026年10月時点の整理）

> 原本：同じフォルダの `1021_github-copilot_features-latest.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 目的：Copilot の機能・プラン・課金・直近の変更の整理
- 検証日：2026-10-21（GitHub Docs と GitHub Changelog を確認。以降の変更は含まない）
- 注意：Copilot は機能名・課金・ポリシーの変化が速い。利用前に必ず公式で再確認する

## 1. できること（機能マップ）

公式の整理では、機能は「補助（Assistive）」「自律（Agentic）」「カスタマイズ」「外部エージェント・モデル・ツール」に分かれる。
利用可否はプラン・クライアント・組織ポリシーで変わる。

| 区分 | 機能 | 要点 | 状態・確認元 |
| --- | --- | --- | --- |
| 補助 | インライン補完／Next Edit | 入力中の続きを提案。**補完は AI Credits を消費しない（無制限）**。Free は月2,000回まで | 課金発表（※1）、プラン表（※2） |
| 補助 | Chat（IDE／github.com／Mobile） | 質問・説明・コード生成 | 公式 |
| 自律 | IDE のエージェントモード | 手元で複数ファイルを編集し、ツールも実行 | 公式 |
| 自律 | Copilot cloud agent | GitHub 上のクラウド環境で調査→計画→実装→PR。起動は Issue／PR／チャット／エージェントパネル／コードスキャンアラート割当／定期実行の Automations／Slack・Teams | 公式（※3） |
| 自律 | Copilot CLI | ターミナルで動くエージェント。ローカルモデル（Ollama 等）の検出に対応 | 全プランで利用可（※2） |
| 自律 | Copilot app（デスクトップ） | 並列セッションを worktree で実行。Issue・PR・自動化を一画面で管理。macOS／Windows／Linux | 2026-06 GA、07 に全プランへ（※4） |
| 自律 | dynamic workflows | 手順をコードで定義し、並列実行・相互検証・チェックポイント再開ができる。`/fleet` との違いは「手順が決定的」なこと | **パブリックプレビュー**、全プラン（※5） |
| 自律 | コードレビュー | PR を読んで指摘。ルールセットで自動依頼も可 | 公式（※6） |
| 自律 | コードスキャンの agentic autofix | アラートを Copilot に割り当てると修正案を作り、CodeQL を再実行して解消を確認し、ドラフト PR を作成 | **GA**（2026-10-15、※7） |
| カスタマイズ | 指示ファイル・プロンプト・スキル・カスタムエージェント | `.github/copilot-instructions.md`、`*.instructions.md`、`AGENTS.md` など | 公式（※8） |
| 外部連携 | MCP サーバー、サードパーティのコーディングエージェント | 組織ポリシーで制御 | 公式（※8） |
| 統制 | ローカルサンドボックス | CLI・app・VS Code（Agent Host）でツール実行を OS レベルで制限。組織が必須化でき、開発者は緩められない。追加費用なし | **GA**（2026-10-07、※9）。既定は無効との報道あり（未確認） |
| 統制 | コンピュータ操作（computer use） | デスクトップアプリをエージェントが操作 | 2026-10-01 リリース（一覧のみ確認。対象・状態は未確認） |

## 2. プランと課金（2026年6月に従量課金へ移行）

### 2.1 プラン（※2、公式プラン表）

| プラン | 月額 | 月間 AI Credits |
| --- | --- | --- |
| Free | 無料 | 割当あり（数値は表に記載なし） |
| Student | 無料（認証済み学生） | 割当あり（同上） |
| Pro | 10 USD | 1,500（基本1,000＋フレックス500） |
| Pro+ | 39 USD | 7,000（基本3,900＋フレックス3,100） |
| Max | 100 USD | 20,000（基本10,000＋フレックス10,000） |
| Business | 19 USD／席 | 1,900／ユーザー |
| Enterprise | 39 USD／席 | 3,900／ユーザー |

- 1 AI Credit ＝ 0.01 USD。使用量はモデルのトークン単価で決まる（※1）。
- cloud agent は Free が対象外、Student〜Max が対象。**Business／Enterprise は取得した表に記載がなく未確認**（契約形態次第なので管理者に確認する）。
- GitHub Enterprise Server では現時点で Copilot は利用不可（※2）。

### 2.2 課金の要点

- 旧「プレミアムリクエスト」は AI Credits に置き換わった（2026-06-01）。年額契約の Pro／Pro+ は満了まで旧方式（※1）。
- **コードレビューは AI Credits に加えて GitHub Actions 分数も消費する**（※1、※6）。
- 組織向けに、コードレビューの課金先を「メンバー（既定）」か「組織」から選べる（2026-10-08）。メンバーの枠が尽きるとレビューは失敗する。組織課金には AI Credits の従量課金の有効化が必要（※10）。
- Business／Enterprise は 2026-10-01 から既存顧客にも座席ごとの前払い請求が始まる（クレカ・PayPal 払いの顧客。※11）。
- 含まれるクレジットは繰り越されず、超過分は予算を設定した場合のみ課金される（検索結果の記述。公式の該当ページでは確認できず、**要確認**）。

## 3. 直近の変更（2026年9〜10月）

| 日付 | 変更 | 影響 |
| --- | --- | --- |
| 09-28 | コードレビューの既定 effort が Lite → **Balanced** | 既存リポジトリにも適用。Lite を明示選択していれば維持（※6） |
| 09-28以降（最短） | cloud agent と github.com／Mobile の Chat を**単一の体験・ポリシーに統合** | Business／Enterprise 管理者は事前にポリシー確認が必要。チャット保持期間が28日→アカウント存続期間に変わる（※11） |
| 10-01 | dynamic workflows（プレビュー）、computer use | §1 |
| 10-02 | コードレビューを REST／GraphQL API から依頼可能（effort も指定可）。Pro 以上で GA | PR 以外の起点から自動化できる（※6） |
| 10-07 | ローカルサンドボックス GA、シークレット検出専用モデル、Claude Haiku 5.5 提供 | §1 |
| 10-08 | コードレビューの組織課金オプション、「許可ユーザーのみがトリガー可」設定 | 個人ライセンスでの外部レビュー依頼を止められる（※10） |
| 10-13 | Gemini 4 Argon 提供 | — |
| 10-15 | コードスキャンの agentic autofix GA、Slack／Teams 連携が複数リポジトリ対応 | — |
| 10-19 | Copilot モデルポリシー API、一部モデルを非推奨化。11月中旬にも非推奨化予定 | **非推奨モデルの一覧は未確認**。使用モデルを固定している場合は個別に確認 |

## 4. 運用で効くノウハウ

1. **ポリシーの階層を先に確認する**：エンタープライズ設定（AI controls）が組織設定より優先される。上位で決まる項目は組織管理者に頼んでも変わらない。
2. **cloud agent の制約を前提に Issue を切る**：1回の実行は1リポジトリ・1ブランチ・1 PR、最大59分。大きな作業は分割する。リポジトリルールやブランチ保護と非互換だとブロックされる（※3）。
3. **コストはモデルとトークンで決まる**：長いセッションや高価なモデルほど消費が大きい。補完は無料枠扱いなので、補完は広く、エージェントは用途を絞る運用が合理的。
4. **コードレビューは二重に課金される**：AI Credits と Actions 分数。課金先（メンバー／組織）と予算を導入前に決める。
5. **統制はサンドボックスと指示ファイルの二段構え**：ローカルのエージェントには除外設定が効かない場面があるため、サンドボックスで実行範囲を制限し、必須化を検討する。
6. **プレビュー機能は本番ルールに載せない**：dynamic workflows など。仕様が変わる前提で試行に留める。

## 5. 検証できなかった点

- Business／Enterprise で cloud agent・コードレビューがどのプランに含まれるか（プラン表の取得が途中で切れた）。
- cloud agent の AI Credits 消費の具体的な計算（公式の課金ページには記載なし）。
- 9/28 の体験統合が実際にいつ有効になったか（「最短」の予告のみ確認）。
- 非推奨になったモデルの具体名（変更履歴の見出しのみ）。
- Pro の含有クレジット：公式プラン表は1,500 credits、検索結果の一部は「10ドル分」と記述しており食い違う。**プラン表を採用**したが要確認。
- 第三者ブログの価格・上限値は公式と食い違うものが多く、採用していない。

## 参考リンク

- ※1 [GitHub Copilot is moving to usage-based billing](https://github.blog/news-insights/company-news/github-copilot-is-moving-to-usage-based-billing/) ／ [Updates to GitHub Copilot billing and plans](https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/) ／ [Copilot billing（Docs）](https://docs.github.com/en/billing/concepts/product-billing/github-copilot-billing)
- ※2 [Plans for GitHub Copilot（Docs）](https://docs.github.com/en/copilot/get-started/plans)
- ※3 [About Copilot cloud agent（Docs）](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)
- ※4 [Copilot app GA](https://github.blog/changelog/2026-06-17-github-copilot-app-generally-available/) ／ [全プランへ提供](https://github.blog/changelog/2026-07-07-github-copilot-app-available-to-all/)
- ※5 [Dynamic workflows](https://github.blog/changelog/2026-10-01-dynamic-workflows-in-copilot-cli-and-the-copilot-app/)
- ※6 [Copilot code review: API support and new default effort level](https://github.blog/changelog/2026-10-02-copilot-code-review-api-support-and-new-default-effort-level/)
- ※7 [Changelog（copilot ラベル）](https://github.blog/changelog/label/copilot/)
- ※8 [GitHub Copilot features（Docs）](https://docs.github.com/en/copilot/get-started/features)
- ※9 [Local sandboxing GA](https://github.blog/changelog/2026-10-07-local-sandboxing-for-gitHub-copilot-now-generally-available)
- ※10 [Copilot code review: New organization billing options and controls](https://github.blog/changelog/2026-10-08-copilot-code-review-new-organization-billing-options-and-controls/)
- ※11 [Upcoming changes to GitHub Copilot policies and billing](https://github.blog/changelog/2026-08-28-upcoming-changes-to-github-copilot-policies-and-billing/)
