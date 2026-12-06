---
name: web-motion-vocabulary
description: Web画面の「動き」を、名前（hover lift・accordion・toast・skeleton など33種）で指定し、アクセシビリティと性能の制約つきで実装するときに使う。「いい感じに動かして」「ダイナミックに」といった曖昧な依頼を具体的な動きの名前に置き換えたい場合、UI にホバー・開閉・スクロール連動・テキスト演出を足す場合、既存の動きをレビューする場合に使う。動きのない静的な見た目の設計（配色・タイポグラフィ）や、画面項目の仕様点検には使わない。
---

# web-motion-vocabulary — 動きを名前で指定して実装する

曖昧な動きの依頼を、**動きの名前＋置き場所＋実装上の制約**に変換してから実装します。
「いい感じに」のまま実装すると、毎回結果がぶれます。

## 役割の限定

- やること: 動きの選定、名前での指示への変換、実装方針の提示、動きのレビュー
- やらないこと: 配色・文字組・レイアウトの設計（`frontend-design` の領域）、アクセシビリティ全般の監査（`web-design-guidelines` の領域）、画面項目の仕様点検（`screen-spec-review` の領域）

## 進め方

1. 依頼の曖昧な表現を拾う（「動かして」「おしゃれに」「ダイナミックに」）
2. 「何を伝えたい動きか」を下の目的表で決める
3. 名前を1〜3個に絞って、**どこに付けるか**とセットで復唱する（例:「カード一覧に hover lift、FAQ に accordion」）
4. 実装し、共通ルール（後述）を満たすか確認する
5. 使った動きの名前を、最後の報告に一覧で書く

## 目的から名前を選ぶ

| 伝えたいこと | 候補 |
|---|---|
| 押せると伝える | hover lift / animated underline / magnetic button |
| 補足を出す | tooltip / modal / accordion / dropdown menu |
| 実績・信頼感 | count-up / marquee |
| 読ませる・物語にする | scroll reveal / scrollytelling / text reveal / typewriter effect |
| 高級感・奥行き | parallax scrolling / 3D tilt effect / aurora background / cursor spotlight |
| 回遊・導線 | sticky header / smooth scroll / page transition |
| 操作に反応する | button press / toggle / like |
| 待っていると伝える | spinner / progress bar / skeleton |
| 結果を知らせる | toast notification / checkmark / swipe |

## 33種の一覧と実装の勘所

### 基本12

| 名前 | 動き | 実装の勘所 | 守ること |
|---|---|---|---|
| hover lift | 乗せるとカードが浮く | `transform: translateY` ＋影の変化 | キーボード focus でも同じ見た目にする |
| animated underline | 下線が左から伸びる | 疑似要素の `scaleX`（`transform-origin: left`） | 現在地の表示と区別する |
| tooltip | 乗せると吹き出し | `role="tooltip"` と `aria-describedby` | focus でも出す。重要情報は入れない |
| dropdown menu | 押すと下に開く | ボタンに `aria-expanded`、Esc で閉じる | 外側クリックで閉じる |
| accordion | 押すと下に開く | `<details>`、または `aria-expanded` ＋ `aria-controls` | 高さ変更は `grid-template-rows: 0fr→1fr` が軽い |
| modal | 中央に窓、背景が暗くなる | `<dialog>` を使う | focus を閉じ込め、閉じたら元の位置へ戻す |
| scroll reveal | 画面に入るとふわっと出る | `IntersectionObserver` か `animation-timeline: view()` | 全セクションに付けない |
| sticky header | 上に貼りつく | `position: sticky` | 高さを小さくし、アンカー移動に `scroll-margin-top` |
| smooth scroll | 目次から滑らかに移動 | `scroll-behavior: smooth` | reduced motion では即時移動にする |
| count-up | 数字が駆け上がる | `requestAnimationFrame` | 最終値を `aria-label` に持たせる |
| marquee | 横に流れ続ける | `translateX` の keyframes、内容を複製 | ホバーで一時停止。複製側は `aria-hidden` |
| typewriter effect | 1文字ずつ打たれる | `steps()` か文字列の逐次描画 | 全文を支援技術に渡す。長文には使わない |

### プロっぽい12

| 名前 | 動き | 実装の勘所 | 守ること |
|---|---|---|---|
| parallax scrolling | 奥と手前の速さが違う | スクロール連動の `transform` | `background-attachment: fixed` をモバイルで使わない |
| scrollytelling | 読み進めると横の図が替わる | `sticky` ＋ 段落ごとの `IntersectionObserver` | 図を替えても文章だけで意味が通ること |
| stacking cards | 次のカードが重なる | `position: sticky` と段ごとの `top` | 枚数は3〜5枚まで |
| text reveal | 1行ずつ下からせり上がる | 行をマスク（`overflow: hidden`）して `translateY` | 見出しなど短い文だけに使う |
| text scramble | 乱れた文字が言葉にそろう | JS で文字を置き換える | 最終文を `aria-label` に持たせる。表示時間は1秒前後 |
| SVG line drawing | 線が順に描かれる | `stroke-dasharray` / `stroke-dashoffset`（`pathLength="1"`） | 描き終えた状態が最終形 |
| 3D tilt effect | カーソルでカードが傾く | `perspective` ＋ `rotateX/Y` | タッチ端末では無効にする。傾きは数度まで |
| magnetic button | ボタンが吸い寄せられる | ポインタ位置から `translate` | `(pointer: fine)` のときだけ。クリック領域は動かさない |
| cursor spotlight | カーソル周りだけ光る | `radial-gradient` ＋ CSS 変数 `--x` `--y` | 暗い背景で使い、文字のコントラストを保つ |
| background color change | 節ごとに地の色が替わる | `IntersectionObserver` で `data-theme` を切替 | 切替後も文字のコントラストを満たす |
| page transition | 幕が上がるように遷移 | View Transitions API | 非対応ブラウザは通常遷移にする |
| aurora background | ぼかした色が動く背景 | ぼかしたグラデーションの `transform` 移動 | 面積を絞る。低性能端末で重くなる |

### 追加9: アプリの小さな動き（操作への反応・待ち・通知）

業務アプリ向け。マーケティング向けの演出と違い、**状態を伝えること**が目的です。

| 名前 | 動き | 実装の勘所 | 守ること |
|---|---|---|---|
| button press | 押すと少し縮んで戻る（93%、すぐ戻す） | `:active` で `transform: scale(.93)` ＋短い transition | 無効状態のボタンには付けない |
| toggle | つまみが滑って色が変わる（0.3秒） | `role="switch"` ＋ `aria-checked`、つまみは `translateX` | 色だけでなく ON/OFF の文字・位置でも区別する |
| like（ハート） | はじけて色がつく（1.3倍にふくらんで戻る） | `aria-pressed` ＋ `scale(1.3)` の短い keyframes | 件数の変化を `aria-live` か状態で伝える |
| spinner | 円の一部が回り続ける（1周0.8秒） | 枠線の一部だけ色を変えて `rotate` | 文言（「読み込み中」）を併記。reduced motion では遅くする |
| progress bar | 進み具合を棒と数字で見せる（0から100%） | `<progress>` か `role="progressbar"` ＋ `aria-valuenow`、幅は `transform: scaleX` | 数字も出す。割合が不明なときは spinner を使う |
| skeleton | 中身の形を灰色で先に見せる（光の帯が約1秒で通る） | 灰色のブロックに `background-position` の移動 | 実際のレイアウトと形を合わせる。reduced motion では光の帯を止める |
| toast notification | 上から滑り込み、約3秒で引っ込む | `role="status"`（失敗は `role="alert"`）、`transform` ＋ `opacity` | 重要・失敗の通知は自動で消さない。ホバー/focus 中は消さない |
| checkmark | 円を描いてから印で完了を示す（線を0.3秒で描く） | SVG の `stroke-dashoffset`（SVG line drawing と同じ手法） | 「完了しました」の文言を併記する |
| swipe | 横に払うと奥のボタンが出る（幅の40%で止める） | `touch-action` ＋ pointer events、`translateX` | 同じ操作をボタン・メニューでも行えること。業務画面では誤操作に注意 |

## 共通ルール（どの動きにも適用）

| ルール | 理由 |
|---|---|
| `prefers-reduced-motion: reduce` のときは動きを止めるか最小にする | 酔いや不快感を避ける。必須扱い |
| アニメーションさせるのは `transform` と `opacity` を基本にする | 幅・高さ・位置の変更はレイアウト再計算で重くなる |
| 動かす時間は 150〜400ms、ページ全体の演出でも 1秒以内 | 長いと操作を待たせる |
| 画面あたりの「見せ場」は1〜2種に絞る | 全部に付けると、何が重要か分からなくなる |
| hover 前提の動きは、タッチ端末と focus で代替する | ホバーできない利用者が情報を失う |
| 動きがなくても情報と操作が成立する | 動きは補助であって、唯一の手段にしない |
| 自動で動き続けるもの（marquee・aurora）は止められるか、控えめにする | 注意を奪い、読みの妨げになる |

## 出力形式

実装後の報告に、次の表を付けます。

| 場所 | 動きの名前 | 目的 | reduced motion 時の挙動 |
|---|---|---|---|

## 引き渡し

- 見た目全体の方向性が決まっていない → `frontend-design` を先に使う
- 実装後のアクセシビリティ・UI 監査 → `web-design-guidelines` を使う

## やってはいけないこと

- 動きの名前を決めずに「いい感じに」で実装する
- 全セクションに scroll reveal、全カードに hover lift を付ける
- reduced motion への対応を後回しにする
- `width` `height` `top` `left` を毎フレーム動かす
- タッチ端末で成立しない hover 専用の導線を作る
- 長文に typewriter effect や text scramble を使う
