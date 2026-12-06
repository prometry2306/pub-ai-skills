# GitHub Copilot app とは（2026年10月時点の整理）

> 原本：同じフォルダの `1021_github-copilot-app.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 目的：`1021_github-copilot_features-latest.md` で「デスクトップの並列セッション管理」と一行で触れた Copilot app を掘り下げる
- 検証日：2026-10-21（GitHub Blog・Changelog・Docs を確認）
- 注意：公式ブログ記事は**テクニカルプレビュー期（2026年5月）の内容**で、現在の状態（GA・全プラン）とは異なる。状態と対象プランは Changelog を優先した

## 1. 一言で

Copilot CLI と Copilot SDK を土台にした**デスクトップアプリ**。複数のエージェントセッションを並列に走らせ、Issue・PR・CI・自動化を一画面で管理する。公式の表現は「エージェント中心の開発のコントロールセンター」。

## 2. 経緯（Changelog で確認）

| 日付 | 状況 |
| --- | --- |
| 2026-05-14 | テクニカルプレビュー（Pro、Pro+、Business、Enterprise の既存利用者） |
| 2026-06-02 | プレビューの提供範囲を拡大（canvases、cloud sessions、cloud automations、CLI セッションの表示などが追加と報じられている） |
| 2026-06-17 | **GA**（macOS／Windows／Linux） |
| 2026-07-07 | **全プランに提供**（Free・Education を含む）。BYOK ならサブスクリプション不要 |

## 3. できること

| 機能 | 内容 | 確認元 |
| --- | --- | --- |
| 並列セッション | セッションごとに専用の git worktree を使い、変更が混ざらない。後片付け不要 | ブログ、Changelog |
| My Work ビュー | 接続したリポジトリのセッション・Issue・PR・バックグラウンド自動化を一覧 | ブログ |
| Canvas | 計画・PR・ブラウザ・ターミナル・ダッシュボードなどを並べる作業面。人もエージェントも編集・承認できる | ブログ |
| 実行場所の選択 | ローカルのサンドボックスか、クラウドのサンドボックスかを選ぶ | ブログ |
| Cloud sessions | 別のデバイスからセッションを続けられる（リモート操作） | ブログ |
| Agent Merge | PR の CI 監視、必須レビュアーの確認、失敗チェックへの対応を行い、条件が満たされればマージまで進める。自動化の範囲は利用者が決める | ブログ |
| Memory++ と `/chronicle` | app・CLI・VS Code・GitHub 上のセッションの文脈を横断して参照 | ブログ |
| クイックチャット、MCP・Skills・自動化の管理 | 素早い質問、連携の管理 | Docs |
| Computer use（任意） | ローカルセッションでデスクトップアプリを操作。**既定は無効**、管理者が無効化可。macOS／Windows のみ。macOS はアクセシビリティと画面収録の権限が必要 | Docs |

## 4. 他の入口との違い

| 入口 | 位置づけ |
| --- | --- |
| IDE（VS Code など） | コードを書く手元の環境。エージェントモードで複数ファイルを編集 |
| Copilot CLI | ターミナルのエージェント。**app の中身（エンジン）でもある** |
| cloud agent | GitHub 上のクラウド環境で Issue から PR を作る。app からも cloud sessions として扱える |
| **Copilot app** | 上記のセッションを**並列に束ねて管理する操作盤**。CLI・クラウドの両方を一つの画面で見る |

app の独自の価値は「エンジン」ではなく、**並列実行の管理（worktree）・横断の文脈（Memory++）・マージまでの自動化（Agent Merge）**の部分にある。

## 5. 導入・統制で押さえる点

- **Business／Enterprise は、管理者がポリシーで Copilot CLI を有効にしないと使えない**（Changelog）。導入前に管理者のポリシーを確認する。
- ローカルサンドボックスは管理設定で必須化でき、開発者は緩められない。クラウド側のサンドボックスは組織がポリシーを定義する（ブログ）。
- コードレビューの強さ（effort）は、ブログ（5月時点）ではリポジトリごとに low／medium とあるが、10月の Changelog では Default／Balanced／Lite が確認できる。**表記が一致しない**ため、設定画面で現在の選択肢を確かめる。
- Computer use は誤操作・意図しない操作の可能性が公式に明記されている。「常に許可」は機密を扱うアプリや影響の大きい操作に使わない。
- BYOK（自前のモデル鍵）では、プロンプトとコードが GitHub を経由せず、設定したプロバイダーへ直接送られる。プロバイダー側の規約確認は利用者の責任。BYOK では `/delegate`、GitHub MCP サーバー、GitHub Code Search が使えない。
- テレメトリはプロンプトやコードを含まない。`COPILOT_OFFLINE=true` で無効化できる（Docs。CLI の記述が中心）。
- 生成物は CLI・SDK と同じ制約（不正確なコード、公開コードとの一致など）を引き継ぐため、レビューとテストが必要。

## 6. 確認できなかった点

- Agentic browsing：Changelog 要約の報道にあるが、公式ブログ本文には機能名が出ない。Canvas の例にブラウザセッションがあるのみ。
- 管理者向けの個別ポリシー項目（app 専用の設定画面）：ブログの範囲を超える記述は未確認。
- Agent Merge、Memory++ の現在の状態（GA か、プレビューか）：ブログはプレビュー期の記述で、10月時点の状態は未確認。
- 認証方式の詳細：「GitHub アカウントでサインイン」まで。
- Business／Enterprise の契約下で app が使えるか：管理者への確認事項。

## 参考リンク

- [GitHub Copilot app: The agent-native desktop experience](https://github.blog/news-insights/product-news/github-copilot-app-the-agent-native-desktop-experience/)（プレビュー期）
- [GitHub Copilot app is now available in technical preview（2026-05-14）](https://github.blog/changelog/2026-05-14-github-copilot-app-is-now-available-in-technical-preview/)
- [GitHub Copilot app generally available（2026-06-17）](https://github.blog/changelog/2026-06-17-github-copilot-app-generally-available/)
- [GitHub Copilot app available to all（2026-07-07）](https://github.blog/changelog/2026-07-07-github-copilot-app-available-to-all/)
- [Application card: GitHub Copilot Agents（Docs）](https://docs.github.com/en/copilot/responsible-use/agents)
