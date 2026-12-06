# Step1: 画面部品IDの発番チェック（作業標準）

SKILL.md の対応表（`<設計書>`、`<実装>`、`<起票先>`）で読み替えて使う。

## 1. 目的とスコープ

テスト・試験項目・設計書を、1つのIDで一意に結べる状態にする。IDが不安定なまま試験項目を起こすと、後で全件を振り直すことになるため、Step2 より前に行う。

| 区分 | 対象 | 内容 |
|---|---|---|
| A. 仕様側 | `<設計書>` | `id` / `function_id` の発番監査 |
| B. 実装側 | `<実装>` | `data-testid` の付与監査。**未実装の画面は B を行わず、監査表に「B 未実施」と書く** |
| C. 是正 | — | 不一致を、仕様修正 / 実装修正 / 起票 に振り分ける |

### セレクタを付ける部品の決め方（kind と type で判定する）

| kind | type | `data-testid` |
|---|---|---|
| 表示部品 | 任意 | 付ける |
| 制御 | ボタン・ボタン群・リンクなど、**操作の起点になるもの** | **付ける**（試験が押す対象。部品の実体でもある） |
| 制御 | 上記以外（表示条件・活性化条件だけを持つもの） | 付けない。**対象部品の状態**として検証する |
| 対象外 | 任意 | 付けない |

「操作の起点になる type」の一覧は、設計書の type 名に合わせて、スクリプト冒頭の `OPERABLE` に書く。

## 2. チェック項目

### A. 仕様側

| # | チェック | 判定基準 | NG時 |
|---|---|---|---|
| A-1 | `id` の存在 | すべての `display_items` に `id` がある | 仕様修正 |
| A-2 | `id` の一意性 | 画面内で重複しない | 仕様修正（実装の `data-testid` も同時に改名） |
| A-3 | `id` の命名 | snake_case。ドット区切りの階層（`<エリア>.<部品>`）は任意 | 仕様修正 |
| A-4 | エリア接頭辞の整合 | **階層を使う設計書のみ**。同一 `component_id` で接頭辞が揃う | 仕様修正 |
| A-5 | `function_id` の存在 | `kind` が表示部品・制御の項目にある | 仕様修正（§5）。採番方針に判断が要るときだけ起票 |
| A-6 | `function_id` の体系 | `S<画面番号3桁>-FN-<コンポーネントID2桁>-<連番2桁>`。画面番号が `screen_id` と一致 | 仕様修正 |
| A-7 | `component_id` との一致 | `function_id` 中のコンポーネントIDが `component_id` と同じ | 仕様修正 |
| A-8 | 連番の重複 | `function_id` が重複しない（欠番は許容） | 仕様修正 |
| A-9 | 対象外の理由 | `kind: 対象外` に、`note` か `constraints` か `type`（廃止など）で理由がある | 仕様修正 |
| A-10 | 参照の実在 | 本文中の `FN-XX-YY` と、`messages[].function_id` が、`display_items` に実在する。**自分自身の `function_id` 行は参照に数えない** | 仕様修正 |
| A-11 | 制御が指す部品の実在 | 操作の起点でない制御（表示条件・活性化条件だけのもの）の `target` が、表示部品か操作部品として定義されている。`target` が無ければ人が確認する | 仕様修正（表示部品を追加） |

A-3 を「任意」にした理由：画面が小さいと階層は不要で、平坦な id でもセレクタとしての一意性は変わらないため。

### B. 実装側

| # | チェック | 判定基準 | NG時 |
|---|---|---|---|
| B-1 | 付与漏れ | §1 で「付ける」部品の `id` すべてに `data-testid` がある | 実装修正 |
| B-2 | 命名一致 | 値が `id` と**完全一致**する（ドットもそのまま） | 実装修正（改名） |
| B-3 | 未知のID | 実装の `data-testid` が設計書にある | 実装修正または仕様追記 |
| B-4 | 過剰付与 | §1 で「付けない」ものに付いていない | 実装修正（削除） |
| B-5 | 動的ID | テンプレートで作る場合、接頭辞が仕様IDと一致し、可変部が `enums` の値 | 実装修正 |
| B-6 | 重複付与 | 同一の値が画面内の複数箇所に出ない | 実装修正 |

### C. 是正の振り分け

| 振り分け | 条件 | 対応 |
|---|---|---|
| 仕様修正 | 設計書側の誤り・記載漏れ（A のNGは原則こちら） | 修正案を作り、**人の承認後に**設計書を直す（§5） |
| 実装修正 | 実装側の付与漏れ・命名不一致（B のNG） | 実装タスクを起票し、`data-testid` を仕様IDへ揃える |
| 起票（未決） | どちらが正か判断できない、採番方針に承認が要る | `<起票先>` に起票し、暫定値で先へ進む |

**仕様が正。** 実装を設計書に合わせるのは B のNGに限る。**「あとで直す」で保留しない。**

## 3. 実施手順

### 3-1. 仕様側の監査（A-1〜A-11）

PyYAML（`yaml.safe_load`）で読み、正規表現でテキストを切らない。結果は標準出力だけで、ファイルは書かない。

```bash
python3 -I - <設計書> <<'PY'
import collections, pathlib, re, sys
import yaml

d = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
OPERABLE = {'ボタン', 'ボタン群', 'リンク'}    # 操作の起点になる type。自分の設計書の type 名に合わせる
items = d.get('display_items') or []
sm = re.fullmatch(r'S(\d{3})', str(d.get('screen_id', '')))
scr = sm.group(1) if sm else None
def s(it, k): return str(it.get(k) or '')
def name(it): return s(it, 'id') or 'no:%s' % it.get('no')
res = collections.OrderedDict()

res['A-1 id欠落'] = [name(i) for i in items if not s(i, 'id')]
res['A-2 id重複'] = [k for k, v in collections.Counter(s(i, 'id') for i in items if s(i, 'id')).items() if v > 1]
res['A-3 命名（snake_case。ドット階層は任意）'] = [s(i, 'id') for i in items if s(i, 'id')
    and not re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*', s(i, 'id'))]
pref = collections.defaultdict(set)
for i in items:
    if '.' in s(i, 'id'): pref[s(i, 'component_id')].add(s(i, 'id').split('.')[0])
res['A-4 接頭辞の揺れ（階層ありの id のみ）'] = {k: sorted(v) for k, v in pref.items() if len(v) > 1}
res['A-5 function_id未採番'] = [name(i) for i in items
    if i.get('kind') in ('表示部品', '制御') and not s(i, 'function_id')]
a6, a7 = [], []
for i in items:
    f = s(i, 'function_id')
    if not f: continue
    m = re.fullmatch(r'S(\d{3})-FN-(\d{2})-(\d{2})', f)
    if not m or (scr and m.group(1) != scr): a6.append(f)
    elif m.group(2) != s(i, 'component_id'): a7.append(f)
res['A-6 体系違反'], res['A-7 component_id不一致'] = a6, a7
fids = [s(i, 'function_id') for i in items if s(i, 'function_id')]
res['A-8 function_id重複'] = [k for k, v in collections.Counter(fids).items() if v > 1]
res['A-9 対象外の理由なし'] = [name(i) for i in items if i.get('kind') == '対象外'
    and not (s(i, 'note') or s(i, 'constraints') or s(i, 'type') in ('廃止', '参照テーブル'))]

def strings(o, key=None):                       # 自分の function_id / id の値は参照に数えない
    if isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, k)
    elif isinstance(o, list):
        for v in o: yield from strings(v, key)
    elif isinstance(o, str) and key not in ('function_id', 'id'):
        yield o
refs = set()
for t in strings(d):
    for m in re.finditer(r'(?:S(\d{3})-)?FN-(\d{2})-(\d{2})', t):
        refs.add('S%s-FN-%s-%s' % (m.group(1) or scr, m.group(2), m.group(3)))
for m in d.get('messages') or []:               # messages の function_id は display_items への参照
    if m.get('function_id'): refs.add(m['function_id'])
res['A-10 未定義参照'] = sorted(refs - set(fids))

ids = {s(i, 'id') for i in items if i.get('kind') == '表示部品' or s(i, 'type') in OPERABLE}
a11 = []
for i in items:
    if i.get('kind') != '制御' or s(i, 'type') in OPERABLE: continue
    tg = i.get('target') or i.get('targets')     # 制御が指す部品を明示するキー。無ければ人が確認する
    tgs = [tg] if isinstance(tg, str) else (tg or [])
    if not tgs: a11.append('%s（target 無し：要確認）' % name(i))
    else: a11 += ['%s -> %s' % (name(i), t) for t in tgs if t not in ids]
res['A-11 制御が指す部品の不在'] = a11

for k, v in res.items():
    print('%-40s %s' % (k, 'OK' if not v else 'NG %s' % (v,)))
PY
```

（`python3 -I -` は標準入力のスクリプトに、引数 `<設計書>` を渡す形。PyYAML が使える Python で実行する）

### 3-2. 実装側の抽出

```bash
grep -rhoE 'data-testid="[^"]*"' <実装のソース> | sed 's/data-testid="//;s/"//' | sort -u
grep -rnE 'data-testid=\{' <実装のソース>     # 動的ID。B-5 の目視確認に使う
```

### 3-3. 突合と是正

抽出結果を §2 の表で判定する。**NGが残っている状態で Step2 へ進まない。** 例外は、採番方針に判断が要るものを起票し、暫定番号で進める場合だけ（出典キーに「暫定」と書き、確定後に更新する）。

## 4. 成果物：ID発番監査表

試験項目一覧の冒頭に残す。

| # | チェック | 結果 | 件数 | 対応 |
|---|---|---|---|---|
| A-1 | `id` の存在 | OK | 0 | — |
| A-5 | `function_id` の存在 | NG | 2 | 修正案を作成。承認待ちの間、暫定 `FN-03-03〜04` で進行 |

実装側（表B）：

| 仕様ID（＝あるべき `data-testid`） | 現行の `data-testid` | 判定 | 対応 |
|---|---|---|---|
| `reason` | `reason-select` | B-2 命名不一致 | 実装修正（改名） |
| `reason_other` | （なし） | B-1 付与漏れ | 実装修正（新規付与） |

是正の振り分け（表C）：仕様修正 / 実装修正 / 起票 の件数と主な内容。

## 5. 補正手順 — 設計書の修正

A のNGは設計書を直して解消する。ただし**設計書の書き換えは、修正案（差分）を人に示し、承認を得てから行う**。承認待ちの間は、暫定値で先へ進んでよい。

| NG | 修正内容 |
|---|---|
| A-1 / A-3 / A-4 | `id` の追記・改名・接頭辞の統一 |
| A-2 | 一方を改名。**実装の `data-testid` も同時に改名** |
| A-5 | そのコンポーネントの**最大連番の次から**、`no` 昇順で追記 |
| A-6 / A-7 | `function_id` を規則どおりに修正（A-7 は `component_id` に合わせる） |
| A-8 | 後発側を新しい連番へ振り直す |
| A-9 | `note` に理由を追記 |
| A-10 | 参照先を実在する `function_id` に直す、または参照先を新規定義する |
| A-11 | 対象の表示部品を追加し、最大連番の次の `function_id` を採る。`no` は通し番号なので再採番してよい |

- **既存の `function_id` は動かさない。欠番は詰めない**（実装・テスト・課題管理から参照されている）
- `function_id` は `component_id` の直後・`name` の前に置く（既存項目とキー順を揃える）
- 承認後の修正で必ず行う：YAML構文の確認（`yaml.safe_load` が通る）→ 設計書から作る生成物（HTML など）があれば再生成 → §3-1 で再監査しNG 0 件を確認 → 波及する文書（試験項目一覧の母集団件数・出典キー、起票先の消し込み）を更新
- 機械的に割り当てた採番は、設計上の意図と食い違うことがある。承認のときに、画面設計の担当者に確認する

### やってはいけないこと

| 禁止 | 理由 |
|---|---|
| 承認前に設計書を書き換える | 修正案の提示が先 |
| 既存の `function_id` を振り直す | 追跡が切れる |
| 実装の命名に合わせて仕様の `id` を変える | 仕様が正 |
| 生成物（HTML など）だけを直す | 次回の生成で消える |
| NGを直さずに Step2 へ進む | IDが動くと試験項目を全件振り直す |

## 6. CI への組み込み

3-1 と 3-2 を突き合わせるスクリプトを CI に置き、`missing_in_impl`（付与漏れ）、`unknown_in_impl`（未知のID）、`over_tagged`（過剰付与）のいずれかが非空なら失敗させる。移行期間中は警告に留め、切替期限を決めて起票先に記録する。

## 7. 完了条件

- [ ] 表A（A-1〜A-11）の判定がすべて記録され、NGは修正済み（承認済み）か、起票済み
- [ ] 設計書を修正した場合、構文確認・再生成・再監査・波及文書の更新が済んでいる
- [ ] 表B（B-1〜B-6）の判定が記録されている（未実装画面は「B 未実施」）
- [ ] 表C に、**振り分けが決まっていない（保留の）是正が 0 件**
