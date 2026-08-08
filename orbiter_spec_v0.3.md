# Orbiter — 仕様書 (Draft v0.3)

**Orbiter — a standalone companion app for Blender**

> ステータス: **命名確定 / アーキテクチャ確定 / UI スタックのみ再検討中 / Phase 0 検証待ち**
> 更新日: 2026-08-02

---

## 0. 版の履歴

| 版 | 内容 |
|---|---|
| v0.1 | 接続方式・スタックの選択肢比較 |
| v0.2 | 方式B 中心へ確定、Phase 1 = 単一 `.blend` 内リネームツールに絞り込み |
| **v0.3** | **アプリ名を Orbiter に確定。一般公開・3 OS 対応を前提に全面改訂。UI スタックを再検討中として明示** |

### v0.2 からの主な変更

| 項目 | v0.2 | **v0.3** |
|---|---|---|
| 名称 | 未定 | **Orbiter**（ブリッジは Orbiter Bridge） |
| 配布 | 個人利用想定 | **一般公開（GitHub Releases 等）** |
| 対応 OS | Windows のみ | **Windows / macOS / Linux** |
| UI スタック | PySide6 で確定 | **PySide6 を第一候補としつつ再検討中**（§9） |
| ライセンス | 未検討 | **公開前提のため要決定**（§12） |

---

## 1. 命名と用語

### 1.1 名称の由来

**Orbiter（オービター）= 周回機。**
Blender の「外側を回りながら、内部を観測し、必要なときだけ接触して作業する」という本アプリの構造をそのまま表しています。

Blender Foundation の商標ポリシーは第三者製品名に "Blender" を含めないことを推奨しているため、独立したブランド名とし、Blender への言及は説明文（"a companion app for Blender"）に留めます。

### 1.2 構成要素の呼称

宇宙機のメタファーで統一します。用語が構造と一致するため、設計の議論がしやすくなります。

| 呼称 | 実体 | 役割 |
|---|---|---|
| **Orbiter** | スタンドアローンアプリ | 本体。UI とロジックを持つ |
| **Orbiter Bridge** | Blender 側の最小アドオン | 通信の受け口。判断を持たない |
| **Docking** | ブリッジへの接続確立 | 接続状態を UI では「Docked / Undocked」と表現 |
| **Payload** | Blender 内で実行されるスクリプト群 | Phase 2 以降のバッチ実行で使用 |
| **Ground Control** | アプリ側のジョブ管理層 | Phase 2 以降 |

### 1.3 識別子

| 用途 | 値 |
|---|---|
| パッケージ ID | `com.aseaki.orbiter` / `com.aseaki.orbiter.bridge` |
| リポジトリ | `orbiter` / `orbiter-bridge` |
| 設定ディレクトリ名 | `Orbiter` |
| プロトコル名 | Orbiter Bridge Protocol (OBP) |
| 既定ポート | 17561 |

> **注意**: `Orbiter` は宇宙飛行シミュレータ（Orbiter Space Flight Simulator）として長年知られた名前が既に存在します。分野が異なるため実害は小さいと考えられますが、**PyPI / GitHub / Blender Extensions 上での名前衝突は別途確認が必要**です。衝突した場合は `orbiter-blender`（説明的な形なら商標ポリシー上も許容範囲）等への退避を想定します。

---

## 2. 確定スコープ

### 2.1 Phase 1 の成果物

**GUI で開いている 1 つの `.blend` ファイルに対して、Orbiter から一括リネームを行う。**

### 2.2 対象データブロック（全 4 カテゴリ）

- オブジェクト / コレクション
- オブジェクトデータ（メッシュ・カーブ・アーマチュア等）
- マテリアル / テクスチャ / 画像
- ボーン / アクション / シェイプキー

### 2.3 リネーム方式

- 正規表現による置換
- 接頭辞 / 接尾辞の付与・除去
- 連番付与 / 命名規則テンプレート適用

> **リテラル（正規表現でない）モードは必ず併設すること。**
> `.` `*` `+` `(` `)` `[` `]` `?` `|` `^` `$` は正規表現では特殊な意味を持ちます。Blender の名前には `Cube.001` のようにドットが日常的に含まれるため、`Cube.001` を検索したつもりが `CubeX001` にもマッチする事故が確実に起きます。
> → UI に「正規表現として扱う」チェックボックスを置き、**既定はオフ**。

### 2.4 対応環境

| 項目 | 内容 |
|---|---|
| Blender | **5.2 LTS のみ**（サポート期限 2028年7月） |
| OS | Windows / macOS / Linux |
| 配布 | 一般公開（GitHub Releases 等） |

---

## 3. アーキテクチャ

```
┌──────────────────────────────────────────────┐
│ Orbiter (standalone app)                      │
│  ┌────────────────────────────────────────┐  │
│  │ UI Layer                                │  │
│  │  - データブロック一覧テーブル              │  │
│  │  - リネームルール設定パネル                │  │
│  │  - Before / After プレビュー              │  │
│  ├────────────────────────────────────────┤  │
│  │ Rename Engine  ← Blender 非依存・純ロジック │  │
│  │  - regex / affix / template / numbering  │  │
│  │  - 衝突検出・二段階リネーム計画生成          │  │
│  ├────────────────────────────────────────┤  │
│  │ Bridge Client                            │  │
│  └───────────────┬────────────────────────┘  │
└──────────────────┼───────────────────────────┘
                   │ OBP (JSON-RPC 2.0)
                   │ 127.0.0.1 only / token auth
┌──────────────────┴───────────────────────────┐
│ Orbiter Bridge (minimal Blender addon)        │
│  ┌────────────────────────────────────────┐  │
│  │ Server Thread     ← 受信のみ・bpy に触れない │  │
│  │        ↓ Queue                           │  │
│  │ bpy.app.timers    ← メインスレッドで実行     │  │
│  │        ↓                                 │  │
│  │ Handlers (ホワイトリスト方式)               │  │
│  └────────────────────────────────────────┘  │
├──────────────────────────────────────────────┤
│ Blender 5.2 LTS (GUI)                         │
└──────────────────────────────────────────────┘
```

### 3.1 なぜ「開いているファイル」には方式B しか使えないのか

GUI の Blender はファイルを開いた時点で内容をメモリ上に読み込んでおり、ディスク上のファイルとは独立しています。裏側から別プロセスの Blender がファイルを書き換えても GUI 側はそれを知らず、**ユーザーが保存した瞬間に古い状態で上書きされ、リネーム結果が消滅します**。最悪の場合は書き込み競合でファイルが破損します。

→ 対象が開いているファイルである以上、**GUI の Blender 本人に実行させる方式B 以外に安全な手段はありません**。

### 3.2 リネームエンジンを Orbiter 側に置く理由

名前の変換ロジック（正規表現適用、連番生成、衝突解決）は Blender API を一切使いません。アプリ側に置くことで：

1. **プレビューが Blender 往復なしで即座に出る**（数百行でもリアルタイム）
2. **Blender を起動せず単体テストが書ける**
3. **Orbiter Bridge を極小に保てる**（＝バグとセキュリティリスクの面積が最小）

Bridge は「一覧を返す」「指定された名前に変える」だけの、判断を持たない実行係に徹します。

---

## 4. データモデル（最も事故が起きやすい箇所）

データブロックは「ファイル全体で一意」なものと「親の中でだけ一意」なものが混在しています。

| 種別 | アクセス経路 | 名前の一意性スコープ | 備考 |
|---|---|---|---|
| Object | `bpy.data.objects` | ファイル全体 | |
| Collection | `bpy.data.collections` | ファイル全体 | |
| Mesh / Curve / Armature (data) | `bpy.data.meshes` 等 | 種別ごとにファイル全体 | Object 名とは独立 |
| Material | `bpy.data.materials` | ファイル全体 | |
| Image | `bpy.data.images` | ファイル全体 | |
| Texture (legacy) | `bpy.data.textures` | ファイル全体 | 使用頻度低 |
| Action | `bpy.data.actions` | ファイル全体 | |
| Node Group | `bpy.data.node_groups` | ファイル全体 | |
| **Bone** | `armature.bones[]` | **そのアーマチュア内のみ** | トップレベル ID ではない |
| **Shape Key (key block)** | `key.key_blocks[]` | **その Key 内のみ** | トップレベル ID ではない |
| Vertex Group | `object.vertex_groups[]` | そのオブジェクト内 | **ボーン名と文字列で紐づく** |
| UV Map | `mesh.uv_layers[]` | そのメッシュ内 | |

### 4.1 設計要件

- UI はフラットな 1 列リストにできない。**「種別」「所有者」の列が必須**（同名 Bone が別アーマチュアに共存しうるため）
- 衝突検出は**スコープ単位**で行う。全体一意と親内一意を同じロジックで扱うと誤判定する

### 4.2 識別子に名前を使わない

リネームツールでは名前そのものが変化の対象です。名前をキーに「一覧取得 → 実行」を行うと、途中で対象を見失います。

Blender のデータブロックが持つ `ID.session_uid`（セッション中不変の整数 ID）をハンドルに使います。

> - 属性名がバージョンによって `session_uuid` / `session_uid` と揺れた経緯あり。**Phase 0 で 5.2 における正確な名称を実機確認**（V2）
> - Bone / Shape Key はトップレベル ID ではないため `session_uid` を持たない。**「親の session_uid + 親内インデックス」の複合キー**が必要

ハンドル書式: `<TYPE>:<parent_uid>[:<index>]`
例: `OBJECT:1042` / `BONE:2077:3`

---

## 5. Orbiter Bridge 仕様

### 5.1 設計方針

**判断しない・最小限・監査可能。** 一般公開する以上、第三者がコード全体を読み切れる規模（数百行）を維持します。

### 5.2 必須事項

**① スレッドマーシャリング**

```
[受信スレッド] --push--> [Queue] --pop--> [bpy.app.timers 登録関数（メインスレッド）]
                                                    ↓
                                               bpy.* を実行
```

`bpy` はスレッドセーフではありません。受信スレッドから直接 `bpy` を触ると **Blender がクラッシュします**。受信スレッドはキューに積むだけに徹します。

**② Undo スタックへの登録**

```python
# Push a single undo step for the whole batch, not per-item.
bpy.ops.ed.undo_push(message="Orbiter: Batch Rename")
```

Python から属性を直接代入した変更は Undo に記録されません。**バッチ全体の最後に 1 回だけ push** することで、Ctrl+Z 一回で全体が戻ります。

**③ ホワイトリスト方式**

任意の Python コードを受け取って `exec` する API は**実装しません**。それは事実上のバックドアです。受け付けるのは定義済みメソッド名のみ。

**④ 明示的な起動**

アドオン有効化と同時に自動起動せず、**ユーザーがパネルの「Start Bridge」を押したときのみ**サーバーを起動します。未使用時にポートが開き続ける状態を避けます。

---

## 6. Orbiter Bridge Protocol (OBP)

### 6.1 基本仕様

| 項目 | 内容 |
|---|---|
| 形式 | JSON-RPC 2.0 |
| Transport | WebSocket（**Phase 0 の V9 次第で TCP + JSON Lines に切替**） |
| Bind | **`127.0.0.1` のみ**（`0.0.0.0` は使用禁止） |
| 既定ポート | 17561 |
| 認証 | 起動時生成トークン。設定ディレクトリのファイル経由で共有 |
| エンコーディング | UTF-8 |

> **トークン認証が必要な理由**: `127.0.0.1` に限定しても、**同一 PC 上の他プロセスからは接続可能**です。ブラウザ上のスクリプトも含みます。認証がなければ、任意の Web ページがローカルの Blender を操作できてしまいます。一般公開する以上、ここは省略できません。

### 6.2 設定・トークンの保存先（OS 別）

| OS | パス |
|---|---|
| Windows | `%APPDATA%\Orbiter\` |
| macOS | `~/Library/Application Support/Orbiter/` |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/orbiter/` |

トークンファイルは**所有者のみ読み取り可**のパーミッション（Unix 系は `0600`）で作成します。

### 6.3 Phase 1 のメソッド

| メソッド | 用途 |
|---|---|
| `session.hello` | 接続確立・Blender バージョン・ファイルパス取得 |
| `session.ping` | 生存確認 |
| `datablocks.list` | 指定種別のデータブロック一覧取得 |
| `datablocks.rename_batch` | 一括リネーム実行 |

**`datablocks.list` レスポンス例**

```json
{
  "jsonrpc": "2.0", "id": 2,
  "result": {
    "items": [
      {
        "handle": "OBJECT:1042",
        "type": "OBJECT",
        "name": "Cube.001",
        "owner": null,
        "users": 1,
        "is_linked": false,
        "is_editable": true
      },
      {
        "handle": "BONE:2077:3",
        "type": "BONE",
        "name": "upperarm_L",
        "owner": "Armature",
        "users": 1,
        "is_linked": false,
        "is_editable": true
      }
    ]
  }
}
```

**`datablocks.rename_batch` リクエスト例**

```json
{
  "jsonrpc": "2.0", "id": 3,
  "method": "datablocks.rename_batch",
  "params": {
    "operations": [
      { "handle": "OBJECT:1042", "new_name": "SM_Body" }
    ],
    "options": {
      "dry_run": false,
      "two_phase": true,
      "undo_push": true,
      "abort_on_conflict": true
    }
  }
}
```

**レスポンスには必ず「実際に適用された名前」を含めること。** Blender 側で自動連番（`.001`）が付いた場合を検出するためです。

---

## 7. リネームエンジン仕様

### 7.1 ルールのパイプライン

複数ルールを順に適用するモデルとします（1 ルールのみでは実用にならないため）。

```
元の名前 → [1. 除去] → [2. 置換] → [3. 接頭辞/接尾辞] → [4. 連番] → 最終名
```

各ルールは有効/無効の切替と順序入替が可能。

### 7.2 テンプレートトークン

| トークン | 意味 |
|---|---|
| `{name}` | 元の名前（そのまま） |
| `{base}` | 元の名前から末尾の `.001` 等を除いたもの |
| `{i}` | 連番。`{i:03}` で 3 桁ゼロ埋め |
| `{type}` | 種別の短縮コード（`SM` / `MAT` / `TEX` 等、マッピング設定可能） |
| `{owner}` | 所有者名（Bone なら所属アーマチュア名） |
| `{g1}` `{g2}` | 正規表現のキャプチャグループ |

例: `{type}_{base}_{i:03}` → `SM_Body_001`

### 7.3 二段階リネーム（衝突回避）

**問題**: `A → B`、`B → C` を順に実行すると、1 手目で既存の `B` と衝突し、Blender が自動的に `B.001` を付けます。

**解決**:

```
Phase 1:  A → __orb_tmp_0__ ,  B → __orb_tmp_1__
Phase 2:  __orb_tmp_0__ → B  ,  __orb_tmp_1__ → C
```

一時名は既存名と衝突しないプレフィックスを使用。**Phase 2 完了前に例外が発生した場合のロールバック手順を定義**しておくこと（中断すると一時名が残るため）。

### 7.4 適用前チェック

| チェック | 挙動 |
|---|---|
| 空文字 | エラー |
| 名前長超過 | Blender の上限（**Phase 0 で実測**）超過で警告 |
| 同一スコープ内の重複 | エラー（またはユーザー選択で自動連番） |
| リンク済みデータ | 変更不可としてグレーアウト |
| 変更なし | スキップ（無駄な操作と Undo 汚染の防止） |

---

## 8. 安全機構

| 機構 | 内容 |
|---|---|
| **プレビュー必須** | 適用前に Before / After の差分を全件表示。変更行のみのフィルタも用意 |
| **ドライラン** | Bridge に送って検証のみ行い、実変更はしないモード |
| **単一 Undo ステップ** | バッチ全体を 1 回の `undo_push` にまとめる |
| **参照スキャン（Phase 1.5）** | ドライバ式・カスタムプロパティ・F-Curve データパスに旧名が含まれる場合に警告 |
| **ネットワーク遮断** | 外部通信は一切行わない。テレメトリ・自動更新確認も実装しない |
| **ログのローカル限定** | ファイルパスを含むログを外部へ送出しない。不具合報告用にパスをマスクする出力モードを用意 |

### 8.1 名前で参照されている箇所（壊れうる対象）

Blender のオブジェクト間参照は基本ポインタなので壊れませんが、**以下は文字列で参照しているため壊れます**。

- ドライバの変数パス
- F-Curve のデータパス（**特にボーン名。リネームするとアクションが効かなくなる**）
- Vertex Group 名とボーン名の対応（**アーマチュアモディファイアはこの名前一致で動作する**）
- カスタムプロパティ内のパス文字列
- Geometry Nodes の名前指定入力
- 外部スクリプトの `bpy.data.objects["OldName"]`

> **Blender がボーンのリネーム時に Vertex Group / F-Curve を自動追従するかは、UI 操作と Python API 経由で挙動が異なる可能性があります。Phase 0 で必ず実機検証してください（V3）。** ここを取り違えると、リグを静かに破壊するツールになります。エラーが出ず「動かなくなるだけ」なので発覚が遅れる、最も危険な失敗形態です。

---

## 9. UI スタック（再検討中）

「配布先の環境に PySide6 が入っていないと動かないのでは」という懸念から再検討中とのことなので、事実関係を整理します。

### 9.1 前提の整理

**PySide6 を採用しても、利用者が Python や PySide6 を導入する必要はありません。** PyInstaller / Nuitka といったツールで、Python 本体・PySide6・アプリコードを 1 つの実行ファイル（またはアプリバンドル）にまとめて配布できます。利用者はダウンロードして起動するだけです。

実際のトレードオフは「動くかどうか」ではなく、**配布サイズ・ビルドの手間・3 OS 分のビルド環境**です。

### 9.2 候補比較

| 候補 | 配布サイズ目安 | 3 OS 対応 | 必要スキル | 備考 |
|---|---|---|---|---|
| **Python + PySide6** | 60〜150 MB | ○（各 OS でビルドが必要） | Python のみ | 表形式 UI が標準で強い。**LGPL のため配布形態に条件あり（§12）** |
| **Python + ブラウザ UI**（ローカル HTTP + 既定ブラウザ） | 15〜40 MB | ◎（ブラウザ任せ） | Python + HTML/CSS/JS | UI は Web 技術。**HTML/JS の比重が上がる** |
| **Python + pywebview** | 30〜60 MB | ○ | Python + HTML/CSS/JS | OS 内蔵 WebView を使うため軽い |
| **Python + Textual**（ターミナル UI） | 20〜40 MB | ◎ | Python のみ | 実装は最速だが、差分プレビュー UI の表現力は劣る |

### 9.3 評価

Python が明確に得意で HTML/JS はそれほどでもない、という前提であれば、**PySide6 が依然として第一候補**です。理由は 2 つ。

1. **本ツールの UI 要件が「数百行のテーブル + セル編集 + 列ソート + 差分表示」であり、これは Qt の `QTableView` が最も得意とする領域**。Web で同等品を作るとテーブルライブラリの選定・調整が必要になります
2. 言語が Python 1 つで完結し、Bridge 側（Blender 内蔵 Python）との思考の切り替えが不要

配布サイズが問題になる場合は Nuitka での圧縮ビルドを検討します。

> **要決定（§12 Q5）**: PySide6 で確定するか、ブラウザ UI 案を試作して比較するか。

---

## 10. ディレクトリ構成

```
orbiter/
├── orbiter/
│   ├── __main__.py
│   ├── core/
│   │   ├── rename_engine.py      # pure logic, no bpy, fully unit-testable
│   │   ├── rules/
│   │   │   ├── regex_rule.py
│   │   │   ├── affix_rule.py
│   │   │   └── template_rule.py
│   │   ├── collision.py          # two-phase rename planner
│   │   └── config.py             # per-OS config dir resolution
│   ├── bridge/
│   │   ├── client.py
│   │   └── protocol.py           # OBP method definitions
│   ├── models/
│   │   └── datablock.py
│   └── ui/
│       ├── main_window.py
│       ├── datablock_table.py
│       └── rule_panel.py
├── tests/
│   └── test_rename_engine.py
└── docs/
    └── obp.md                    # single source of truth for the protocol

orbiter-bridge/                   # separate repository
├── __init__.py
├── server.py                     # receive-only thread
├── dispatcher.py                 # queue + bpy.app.timers marshalling
├── handlers/
│   ├── session.py
│   └── datablocks.py
└── ui_panel.py                   # Start / Stop Bridge
```

---

## 11. Phase 0（実機検証）— 実装前に必ず確認

| # | 検証項目 | 確認できないと困ること |
|---|---|---|
| V1 | `bpy.app.timers` による受信キューのマーシャリングが安定動作するか | 全体が成立しない |
| V2 | Blender 5.2 における `session_uid` の正確な属性名と挙動 | ハンドル設計が破綻 |
| V3 | **Bone リネーム時に Vertex Group / F-Curve が自動追従するか**（UI と Python API で差があるか） | **リグ破壊の危険** |
| V4 | Bone のリネームが Object Mode で可能か、Edit Mode が必要か | 実装方針が変わる |
| V5 | Shape Key / Bone の複合キーハンドルが実用に耐えるか | UI 設計に影響 |
| V6 | データブロック名の最大長 | 検証ルールの実装 |
| V7 | `undo_push` でバッチ全体が 1 手で戻るか | UX の根幹 |
| V8 | 数百件の一括リネームの所要時間 | UI のブロッキング判断 |
| V9 | **Blender 内蔵 Python で WebSocket ライブラリが使えるか** | Transport 選定（不可なら標準 `socket` + JSON Lines に切替） |
| V10 | 3 OS それぞれで Bridge が起動しポートを開けるか（macOS のファイアウォール確認ダイアログ等） | 配布可否 |

> **V9 は特に重要**です。Blender 内蔵 Python には pip パッケージを自由に入れられない前提で設計すべきで、外部依存なしで実装できる**改行区切り TCP + JSON** への切替余地を残します。一般公開するなら「利用者に pip install を要求しない」ことは実質的な必須条件です。

---

## 12. 未決事項

| # | 項目 |
|---|---|
| Q1 | 既存の命名規則（Unity 向けの `SM_` / `MAT_` 等）はあるか。あれば `{type}` マッピング表に反映 |
| Q2 | ルール再計算時、手動編集した行を保持するか破棄するか |
| Q3 | リネームプリセット（ルールセット）の保存・読込は Phase 1 に含めるか |
| Q4 | 左右対称命名（`.L` / `.R`）の反転機能は必要か |
| Q5 | UI スタックを PySide6 で確定するか、ブラウザ UI 案を比較検証するか（§9） |
| Q6 | **公開ライセンスの決定。** Bridge 側は `bpy` を使うため GPL 系が自然。Orbiter 本体は Blender コードを含まないため選択の自由があるが、**PySide6 は LGPL のため動的リンク・差し替え可能性の確保などの条件がある**。要確認 |
| Q7 | `Orbiter` の名前衝突確認（PyPI / GitHub / Blender Extensions） |
| Q8 | Bridge の配布形式（Blender Extensions 形式か、単純な zip か） |
| Q9 | バージョン付与規則（Orbiter 本体と Bridge のバージョン整合をどう取るか） |

---

## 13. 次のアクション

1. §12 の Q5（UI スタック）と Q7（名前衝突）を先に確定
2. **Phase 0 の V1〜V10 を実機検証**（最優先。設計の前提が複数ぶら下がっている）
3. 検証結果を反映して v0.4（実装仕様）へ

---

*本文書には未検証の技術前提が含まれます。§11 の検証を経ずに実装へ進むと、特に V3（ボーンリネーム時の参照追従）で不可逆なデータ破損を招く可能性があります。*
