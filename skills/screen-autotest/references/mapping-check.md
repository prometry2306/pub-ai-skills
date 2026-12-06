# Step4: 抜け漏れマッピング検査

目的は、「どの試験項目にも割り当てられていない仕様」を出すこと。双方向で検査する。`<設計書>`、`<実装>`、`<起票先>` は SKILL.md の対応表で読み替える。

| 方向 | 検出するもの |
|---|---|
| 仕様 → 試験項目 | **未割当**（試験されていない仕様） |
| 試験項目 → 仕様 | **残骸**（仕様から消えたのに残っている試験項目） |

## 4-1. 仕様 → 試験項目

### 母集団

| 母集団 | キー | 除外 |
|---|---|---|
| 表示項目 | `display_items[].function_id`（`kind: 制御` の操作部品を含む） | `kind: 対象外`（理由を記録） |
| アクション | `actions[].id` | なし |
| メッセージ | `messages[].id` | なし |
| 参照テーブル | `<テーブルid>#<行番号>`（`rows` の行ごと） | なし |
| レイアウト状態 | `layout_states[].key` | なし |

### 母集団を数えるスクリプト

PyYAML で読む。`actions`、`messages`、`layout_states` の位置・インデント・id の前置（`act.`、`msg.` など）に依存しない。出力先は第2引数（省略時は一時ディレクトリを作り、そのパスを表示する）。

```bash
python3 -I - <設計書> [出力ディレクトリ] <<'PY'
import json, pathlib, re, sys, tempfile
import yaml

spec = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(tempfile.mkdtemp(prefix='spec_'))
out.mkdir(parents=True, exist_ok=True)
d = yaml.safe_load(spec.read_text(encoding='utf-8'))
PLACEHOLDER = re.compile(r'確認が要る|要確認|未定|未確定|TBD')   # 自分の設計書の書き方に合わせる

pop = {k: [] for k in ('display_items', 'function_id', 'excluded', 'action',
                        'message', 'reference_row', 'layout_state', 'placeholder')}
for it in d.get('display_items') or []:
    key = it.get('function_id') or it.get('id')
    pop['display_items'].append(key)
    if it.get('kind') == '対象外':
        pop['excluded'].append(key)
    elif it.get('function_id'):
        pop['function_id'].append(it['function_id'])
    for k in ('text', 'constraints'):
        if PLACEHOLDER.search(str(it.get(k, ''))):
            pop['placeholder'].append('%s.%s' % (key, k))
pop['action'] = [a['id'] for a in d.get('actions') or []]
pop['message'] = [m['id'] for m in d.get('messages') or []]
for t in d.get('reference_tables') or []:
    for i, row in enumerate(t.get('rows') or [], 1):      # columns は数えない
        key = '%s#%d' % (t['id'], i)
        pop['reference_row'].append(key)
        if PLACEHOLDER.search(json.dumps(row, ensure_ascii=False)):
            pop['placeholder'].append(key)
pop['layout_state'] = [s['key'] for s in d.get('layout_states') or []]

print(json.dumps({k: len(v) for k, v in pop.items()}, ensure_ascii=False))
(out / 'population.json').write_text(json.dumps(pop, ensure_ascii=False, indent=2), encoding='utf-8')
print('出力:', out / 'population.json')
PY
```

`placeholder` は、値が「確認が要る」「未定」などの行・項目（正規表現は `PLACEHOLDER` で調整する）。**件数が想定と合わない状態で先へ進まない。**

### 突合（カバレッジの計算）

試験項目マッピング表（見出しに「試験項目ID」「出典キー」を持つ表）を読み、母集団ごとと合計の、割当済・率・未割当を出す。状態が「廃番」の行は数えない。

```bash
python3 -I - population.json マッピング表.md <<'PY'
import json, pathlib, re, sys
# 使い方: python3 cov.py population.json mapping.md
pop = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
used, ci, si = set(), None, None
for line in pathlib.Path(sys.argv[2]).read_text(encoding='utf-8').splitlines():
    if not line.startswith('|'):
        ci = None
        continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if '出典キー' in cells and '試験項目ID' in cells:      # マッピング表の見出し行
        ci = cells.index('出典キー')
        si = cells.index('状態') if '状態' in cells else None
        continue
    if ci is None or ci >= len(cells) or set(line) <= set('|-: '):
        continue
    if si is not None and si < len(cells) and '廃番' in cells[si]:
        continue
    used |= {t for t in re.split(r'[\s,、/]+', cells[ci].replace('`', '')) if t and t != '—'}

targets = ['function_id', 'action', 'message', 'reference_row', 'layout_state']
known = {k for g in targets + ['excluded'] for k in pop[g]}
tot_n = tot_a = 0
print('| 母集団 | 対象 | 割当済 | 率 | 未割当 |')
for g in targets:
    miss = [k for k in pop[g] if k not in used]
    n, a = len(pop[g]), len(pop[g]) - len(miss)
    tot_n, tot_a = tot_n + n, tot_a + a
    print('| %s | %d | %d | %.1f%% | %s |' % (g, n, a, 100.0 * a / n if n else 100.0, ', '.join(miss) or '—'))
print('| 合計 | %d | %d | %.1f%% | |' % (tot_n, tot_a, 100.0 * tot_a / tot_n if tot_n else 100.0))
print('残骸（出典キーが設計書にない）:', sorted(used - known) or 'なし')
PY
```

試験コードのIDを数えるときは、`grep -rhoE '\bs[0-9]{2}-[vp][0-9]{3}\b' <試験コードのディレクトリ> | sort -u` を使い、マッピング表のIDと比べる。

### 未割当の分類（必須）

| 分類 | 対応 | 記録先 |
|---|---|---|
| 試験可能だが未着手 | マッピング表に項目を追加（状態「未着手」） | 試験項目一覧 |
| 自動試験に適さない | 理由を明記して除外（外部システム側の挙動、**到達できない組み合わせ**など） | 試験項目一覧の「対象外」行 |
| 仕様が不足していて項目を起こせない | 起票する。値が placeholder（「確認が要る」など）の行・項目は、**期待値にせず**、ここに入れて理由を残す | `<起票先>` |

「未割当 0 件」を目指さない。**理由なしの未割当が 0 件**であることが条件。

### 起票先の書式（1 行の表）

| 起票ID | 出典キー | 内容 | 種別 | 起票日 | 状態 |
|---|---|---|---|---|---|
| C-1 | `return_guide#1` | 案内文が「確認が要る」のまま。期待値を決められない | 仕様不足 | 2026-12-06 | 未決 |

種別は、仕様不足 / 採番 / 判断（`grilling` へ渡すもの）/ 推測（設計書に条件の記述がなく、自由文から読んだもの）。

## 4-2. 試験項目 → 仕様（残骸の検出）

| 検出 | 意味 | 対処 |
|---|---|---|
| 出典キーが設計書にない | 仕様削除後の残骸 | テストを削除、または仕様へ差し戻す（突合スクリプトの「残骸」） |
| 出典キーが空 | 出典を持たせていない | 出典を特定する。できなければ仕様の欠落として起票 |
| 同じIDが複数箇所にある | 採番ミス | 片方を廃番にして再採番 |

残骸は 0 件であること。

## 4-3. `data-testid` の整合

Step1 の B-1〜B-6（`id-audit.md`）を、実装がある場合に再確認する。実装が無い画面は「判定不能」と記録する。

## 4-4. 判定

| 指標 | 基準 |
|---|---|
| カバレッジ率 | **母集団別と合計の両方**を出す。合計 = 割当済の総数 ÷ 対象の総数。目標は**合計 90% 以上**。ただし母集団別に率が極端に低いものがあれば、理由を添える（合計だけだと隠れる） |
| 理由なしの未割当 | 0 件 |
| 残骸 | 0 件 |
| `data-testid` 不整合 | 0 件（実装がある場合。移行期間中は警告可） |

### 試験項目の状態

未着手 / 着手 / 完了 / **保留** / 廃番。「保留」は、**期待値が仕様どおりに決まらない**項目（placeholder、設計書内の矛盾、到達できるか不明な組み合わせ）。保留には起票ID を必ず付け、確定後に期待値を更新する。保留の項目も出典キーを持つので、カバレッジでは割当済に数えてよいが、**保留でない項目が1件も紐づかないキーは、表3 に注記する**。

## 出力形式

試験項目一覧に次の3表を残す。

### 表1: カバレッジサマリ（突合スクリプトの出力）

| 母集団 | 対象 | 割当済 | 率 |
|---|---|---|---|
| `function_id` | 8 | 8 | 100% |
| `actions` | 2 | 2 | 100% |
| `messages` | 2 | 2 | 100% |
| `reference_tables` 行 | 5 | 1 | 20% |
| `layout_states` | 3 | 3 | 100% |
| **合計** | 20 | 16 | **80%** |

上の数値は、架空の `examples/support-desk/08_screen_spec/s02.yml` に対する実測値（このスクリプトで確認）。

### 表2: 試験項目マッピング

| 試験項目ID | 出典キー | 対象 `display_items[].id` | 観点 | 区分 | 層 | テストファイル | 状態 |
|---|---|---|---|---|---|---|---|

項目が多いときは別ファイルに分け、表1・表3 をサマリ側に残す。

### 表3: 未割当リスト（分類付き）

| 出典キー | 名称 | 分類 | 理由・対応先 |
|---|---|---|---|
| `return_guide#1` | 案内文（サイズ違い） | 仕様不足 | 値が「確認が要る」。`<起票先>` C-1 |
| `legacy_memo` | 旧・担当者メモ欄 | 対象外 | 廃止済み。母集団から除外 |

## CI への組み込み

突合スクリプトを CI に載せ、カバレッジ率が基準未満、または残骸が 1 件でもあれば失敗させる。導入初期は警告に留め、母集団を埋め終えた時点で失敗条件へ切り替える（期限を決めて記録する）。
