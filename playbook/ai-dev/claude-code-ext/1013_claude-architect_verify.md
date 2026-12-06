# 「Claude Architect になる（会社がパートナーでなくても）」の検証 — Anthropic の公式情報で確かめる

> 原本：同じフォルダの `1013_claude-architect_verify.html` から、機械的に md にしたもの。表示の細部（色、並べ替えなど）は、html の側が正。

- 位置づけ: 調査ノート。要約の内容を、Anthropic の公式ページで確かめた
- 元の記事: Medium「Becoming a Claude Architect (Even If Your Company Isn't a Partner)」（Dare To Be Better、Sep 29）<https://medium.com/dare-to-be-better/becoming-a-claude-architect-even-if-your-company-isnt-a-partner-216bd07c389b>
- 検証日: 2026-10-13（公式ページの状態はこの時点のもの。**料金・条件は変わりうる。受験・申込の前に、必ず最新の公式ページを確認すること**）

## 1. 確認に使った公式情報

| 資料 | 内容 | 日付 |
| --- | --- | --- |
| Anthropic「Claude Partner Network に1億ドルを投資」 | パートナーネットワークの開始、Architect Foundations の提供開始 | 2026-03-12 |
| Claude ブログ「Four role-based certifications…」 | 4つの認定の紹介、受験資格、Pearson・Credly | 2026-07-23 |
| Anthropic「Services Track and Partner Hub」 | パートナーの階層（Registered／Select／Preferred／Global Premier）の条件 | 2026-06-03 |
| パートナーハブ（Anthropic Partner Academy）の「認定の受験資格」「認定の FAQ」「認定の一覧」ページ | 受験資格、料金、割引、再受験、更新、各種規程 | 日付の表示なし（取得時点の内容） |

> 取得方法の注意: WebFetch（取得内容を小型モデルで抽出する方式）で読んだ。**抽出結果に基づく整理**であり、逐語の全文ではない。「試験ガイド（PDF）」は、リンクの存在だけを確認し、**中身は取得していない**。

## 2. 検証結果

### 2.1 公式で確認できたもの（記事の記述と一致）

| 記事の記述 | 結果 | 公式の根拠 |
| --- | --- | --- |
| 2026年3月12日に Claude Partner Network を開始、1億ドルの投資。認定も同時に開始 | 一致 | Anthropic の発表（2026-03-12）。1億ドルは「初期投資」で、トレーニング、専任の技術支援、共同の市場開発に使う。Architect Foundations は同日から**パートナー向けに**提供 |
| 参加は無料。「Claude を市場に出す組織なら、どこでも対象」 | 一致 | 同発表（"Any organization that is bringing Claude to market is eligible to join"、"Membership is free of charge"） |
| 受験できるのは、パートナーネットワークの組織の所属者のみ。個人のメールは不可 | 一致 | 認定の FAQ・受験資格のページ。組織のパートナー記録に登録された**ドメインの会社メール**でサインインする。**未登録のドメインは、partner-support@anthropic.com に連絡して追加を依頼（7〜10日）** |
| 18歳以上、受付で公的な身分証 | 一致 | 同 |
| Pearson VUE（会場またはオンライン） | 一致 | 同（ブログは「Pearson Professional Assessments」と表記） |
| 4種類の認定。Architect Foundations は **$125**、Professional は **$175** | 一致 | 認定の FAQ・一覧のページ。**Associate: Foundations $99／Developer: Foundations $125／Architect: Foundations $125／Architect: Professional $175**（パートナー割引の適用前、米ドル）。支払いは、Anthropic Partner Academy でクレジットカード |
| 「3月は1種類で、今は4種類」 | 一致 | ブログ（2026-07-23）が、Associate、Developer Foundations、Architect Professional の3つを新設として紹介 |
| 試験時間は約120分、**合格点は 720／1000（換算値）** | 一致 | FAQ。制限時間120分（受付・説明・アンケートを含めた座席の時間は約135分）。採点は 100〜1,000 で、**4つの認定すべてで 720点が合格** |
| パートナー階層による割引: Select／Preferred／Global Premier は **50%引き**、Global Premier は **2026-12-31 まで無料** | 一致 | FAQ。Registered は割引なし。Global Premier は、期限後は 50%引き |
| 再受験: 待機は 14日 → 30日 → 90日、**12か月で最大4回** | 一致 | FAQ。認定ごとに適用。**受験料は全額**（階層の割引は適用される） |
| 有効期間 12か月。**更新は無料で、監督なしの評価**。失効すると全額で受け直し | 一致 | FAQ（Partner Academy 上の評価）。**更新の詳細は、最初の更新時期の前に案内される予定** |
| Credly のバッジと PDF の証明書。個人のメールを Credly に追加すると、転職しても使える | 一致 | FAQ |
| 「認定者数が、パートナーの階層に直結する」（Select 10人、Preferred 100人、Global Premier 1,000人） | 一致 | Services Track の発表。**Select: 認定個人10人以上**（+ 過去12か月で本番稼働の共同顧客2社以上、公開事例1件以上）／**Preferred: 100人以上**（+ 共同顧客15社、公開事例3件）／**Global Premier: 1,000人以上**（+ 3地域以上で共同顧客100社、公開事例15件、経営幹部スポンサー付きの共同事業計画）。記事は人数だけを挙げていたが、**他の条件も同時に要る** |
| 「数万社が申請」 | 一致 | Services Track の発表: **40,000社以上が申請、10,000人以上のコンサルタントが認定を取得** |
| 「一般には未公開。公開日の発表もない」 | 一致 | FAQ: 現時点では、パートナーネットワークの組織のみが対象。一般向けの提供予定は、**記載なし** |
| 無料の講座の修了証は、認定ではない | 一致 | FAQ: Claude Academy の修了証は、コースの修了とクイズの合格の記録で、認定試験とは別物。Claude Academy は公開で、無料 |

### 2.2 記事と異なる、または公式で確認できなかったもの

| 記事の記述 | 結果 | 内容 |
| --- | --- | --- |
| **「Foundations を受けずに Professional を受けられる（段階の鍵はない）」** | **未確認** | FAQ は「Foundations と Professional は**別々の試験**。Foundations から Professional への**自動移行はない**」と述べるだけで、前提条件の有無は書いていない。ブログは「すべての認定の道筋は、Foundations から始まり、Professional へ進む」と述べるが、**受験の前提とは明記していない**。申し込む前に、公式に確認する |
| **「60問」** | 公式で未確認 | 公式の FAQ に問題数の記載はない（制限時間と点数のみ）。60問は、Timo の解説ページ（第三者）にある（CCAR-F は60問、CCAR-P は63問と記載） |
| **出題の配分（エージェントの設計27%、Claude Code の設定20%、プロンプトと構造化出力20%、ツール設計と MCP 18%、コンテキストと信頼性15%）** | **公式で未確認** | **試験ガイド（PDF）へのリンクは、4試験すべてにある**が、中身は取得できていない。配分は、第三者の受験対策のサイトの記述で、「Anthropic は公開ページで配分を出していない」と述べるサイトもある。**試験ガイドで確認する** |
| 「裏口」の Your AI Department（四半期 $149） | **確認できなかった** | 検索で、この会社と料金は見つからなかった |
| 「裏口」の Timo Labs（2か月 $50） | **一部のみ確認** | Timo は、**Amotion AI のブランド**で、同社は「Claude Partner Network の認定を受けている」と自ら記載。勤務先がパートナーでない場合に、**Timo のコンサルタントとして登録**する方法を案内し、**コンサルティング契約**を結ぶ。**「Anthropic は Timo Labs を後援・承認していない」と明記**。**「$50」は、取得したページに記載がなかった**（参加料金は「記載なし」）。ページは「Last verified 2026-10-07」と表記（第三者の自己申告） |
| 「無料の講座は20以上。Claude Code in Action、Intro to MCP など」 | 未確認 | Claude Academy が無料・公開であることは確認。講座の数と名称は、取得していない |
| 「バッジの価値は、雇用主にとって大きく、転職には小さい」 | 評価（筆者の意見） | 検証の対象外。**階層の条件に認定者数があること**は、公式で確認できた（雇用主にとって意味がある、という根拠にはなる） |

### 2.3 公式で新たに分かったこと（記事にない情報）

| 項目 | 内容 |
| --- | --- |
| **日本語での受験** | **試験と準備の教材は、英語と日本語で提供**（FAQ） |
| 登録の有効期間 | 登録は5年間有効 |
| 試験の受け方 | 資料、AI アシスタント、ブラウザの翻訳ツールは**使えない**。形式は、**多肢選択と、シナリオ形式の複数選択** |
| 予約の変更・取り消し | **試験の48時間前まで**。直前や無断欠席は、**受験料が没収**。返金は、Pearson での取り消しだけではされず、certifications-support@anthropic.com へ連絡 |
| 氏名 | Pearson の氏名は、**政府の身分証と完全に一致**（Latin 文字のみ）。修正は**24時間以上前**に依頼。当日に不一致だと、入場できず、**料金が没収** |
| 配慮の申請 | **10日以上前**に、Pearson の申請から |
| 異議の申し立て | 結果の通知から**14日以内**、Pearson へ。争った設問があっても、それだけで合否は変わらない |
| 受験できない地域 | ベラルーシ、キューバ、北朝鮮、ロシア、シリア、ウクライナの一部地域の身分証は、オンライン受験（OnVUE）で使えない。**イランは、2026年9月8日から提供停止** |
| 支払い | クレジットカード。**一括購入・請求の一本化は未対応**（準備中） |
| 準備 | 試験ガイド（出題範囲と例題を含む）。**旧プラットフォームの模擬試験は廃止**。Associate は、パートナーの階層の基準に**算入されない** |
| 階層の運用 | 昇格は、毎年 1月1日・7月1日（2026年は 10月1日にも追加の審査）。降格は、12月31日の年次審査のみで、90日前の通知がある。「認定実務者」は、**有効な認定を持ち、過去90日以内に Claude を使った人**。認定者の総数は、Partner Portal で毎週更新（個人の内訳は見られない） |
| 問い合わせ | 登録・支払い・結果・氏名: certifications-support@anthropic.com。ドメイン・割引: partner-support@anthropic.com |

## 3. 総合評価

記事の**事実の部分（料金、割引、再受験、更新、パートナーの制度、受験資格）は、公式の情報とほぼ一致**した。信頼できる整理である。一方、次の3点は、**申し込む前に、公式で確認する**。

1. **Professional を、Foundations なしで受けられるか**（記事は「できる」と述べるが、公式は前提を明記していない）
2. **出題の配分と問題数**（公式の試験ガイド PDF で確認）
3. **「裏口」の条件**（Timo の参加料金は確認できず、Your AI Department は見つからなかった。**Anthropic は、これらを承認していない**）

受験を検討する場合の進め方:

1. **会社がパートナーか**を確認する（Partner Network の参加は無料。会社が申請すれば、メールのドメインが登録される。**ドメインの追加には7〜10日**）
2. 公式の**試験ガイド（PDF）**で、出題範囲と例題を確認する（日本語版があるかも確認）
3. 無料の **Claude Academy** で準備する（修了証は認定ではない）
4. 料金は、**自社のパートナー階層の割引を確認**してから決める（Registered は割引なし）
5. 予約は、**氏名の一致、48時間前までの変更、使えない持ち込み**に注意する
6. 「裏口」を使う場合は、**契約書を読み**、Anthropic が承認していないことを理解したうえで、**1回の試験のためと割り切る**（記事の筆者も同じ見方）

## 4. 確認できなかったもの

- **試験ガイド（PDF）の中身**（出題範囲、配分、例題、問題数）
- **日本語の試験・教材の、詳細**（範囲、提供の時期）
- Professional の受験に、Foundations が必要か
- Your AI Department の存在と料金。Timo の参加料金
- 無料の講座の数と名称
- 公式ページの**更新日**（パートナーハブのページには日付の表示がなかった）

## 参考リンク

- Anthropic「Claude Partner Network」: <https://anthropic.com/news/claude-partner-network>
- Claude ブログ「Four role-based certifications」: <https://www.claude.com/blog/four-role-based-claude-certifications>
- Anthropic「Services Track and Partner Hub」: <https://www.anthropic.com/news/services-track-partner-hub>
- パートナーハブ「認定の FAQ」: <https://anthropic-partners.skilljar.com/page/faq-certifications>
- パートナーハブ「受験資格」: <https://anthropic-partners.skilljar.com/page/certification-eligibility>
- パートナーハブ「認定の一覧」: <https://anthropic-partners.skilljar.com/page/partner-certifications>
- Timo（第三者。Amotion AI のブランド）: <https://www.timolabs.dev/claude-certified-architect>
