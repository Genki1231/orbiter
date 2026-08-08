# Orbiter Bridge Protocol (OBP)

> **ステータス: Draft — 未確定**
> このファイルは **OBP の唯一の正（Single Source of Truth）** です。
> アプリ側（`orbiter/bridge/`）と Bridge 側（`orbiter_bridge/handlers/`）の実装は、必ずここを参照します。
> 片方の実装だけを変更してはいけません。**このファイルを先に更新してから、両側を同じコミットで変更**します。

---

## 0. 確定していない事項

実装前に確定が必要です。`docs/phase0_checklist.md` の検証結果を反映してください。

| 項目 | 状態 | 依存する検証 |
|---|---|---|
| Transport（WebSocket か TCP + JSON Lines か） | **未確定** | V9 |
| ハンドルの属性名（`session_uid` / `session_uuid`） | **未確定** | V2 |
| Bone / Shape Key のハンドル形式 | **未確定**（インデックスの安定性次第） | V5 |
| エラーコードの割り当て | **未定義** | — |
| 名前長の上限値 | **未確定** | V6 |

---

## 1. 基本仕様

| 項目 | 内容 |
|---|---|
| 形式 | JSON-RPC 2.0 |
| Transport | **未確定**（第一候補 WebSocket / 代替 TCP + JSON Lines） |
| Bind アドレス | **`127.0.0.1` のみ**（`0.0.0.0` は使用禁止） |
| 既定ポート | 17561 |
| 認証 | Bridge 起動時に生成するトークン。設定ディレクトリのファイル経由で共有 |
| エンコーディング | UTF-8 |

### なぜトークン認証が必須なのか

`127.0.0.1`（自分自身を指すアドレス）に限定しても、**同じ PC 上で動いている他のプロセスからは接続できます**。
これにはブラウザで開いた Web ページ上の JavaScript も含まれます。
認証がなければ、任意の Web ページがローカルの Blender を操作できてしまうため、省略できません。

### トークンファイルの保存先

| OS | パス |
|---|---|
| Windows | `%APPDATA%\Orbiter\` |
| macOS | `~/Library/Application Support/Orbiter/` |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/orbiter/` |

Unix 系ではパーミッション `0600`（所有者のみ読み書き可）で作成します。

---

## 2. ハンドル形式

データブロックを指す識別子です。**名前は使いません**（リネームの過程で名前自体が変化し、対象を見失うため）。

```
<TYPE>:<uid>[:<index>]
```

| 例 | 意味 |
|---|---|
| `OBJECT:1042` | `session_uid` が 1042 のオブジェクト |
| `BONE:2077:3` | `session_uid` が 2077 のアーマチュアの、4 番目のボーン |

Bone と Shape Key はトップレベルのデータブロックではなく `session_uid` を持たないため、
**「親の uid + 親の中でのインデックス」の複合キー**を使います（形式は V5 の検証結果で確定）。

---

## 3. メソッド一覧（Phase 1）

| メソッド | 用途 | 状態 |
|---|---|---|
| `session.hello` | 接続確立・Blender バージョンとファイルパスの取得 | 未実装 |
| `session.ping` | 生存確認 | 未実装 |
| `datablocks.list` | 指定種別のデータブロック一覧取得 | 未実装 |
| `datablocks.rename_batch` | 一括リネームの実行 | 未実装 |

> **ホワイトリスト方式**: 受け付けるのはこの表にあるメソッド名のみです。
> 任意の Python コードを受け取って実行する API は**実装しません**（事実上のバックドアになるため）。

---

### 3.1 `datablocks.list`

**レスポンス例**

```json
{
  "jsonrpc": "2.0",
  "id": 2,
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

| フィールド | 意味 |
|---|---|
| `owner` | 所有者名。Bone なら所属アーマチュア名。トップレベルなら `null` |
| `is_linked` | 外部ファイルからリンクされたデータか（true ならリネーム不可） |
| `is_editable` | UI でリネーム操作を許可してよいか |

---

### 3.2 `datablocks.rename_batch`

**リクエスト例**

```json
{
  "jsonrpc": "2.0",
  "id": 3,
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

| オプション | 意味 |
|---|---|
| `dry_run` | 検証のみ行い、実際には変更しない |
| `two_phase` | 一時名を経由する二段階リネームで名前衝突を回避する（§4） |
| `undo_push` | バッチ全体の最後に `undo_push` を **1 回だけ**実行する |
| `abort_on_conflict` | 衝突を検出したらバッチ全体を中止する |

**レスポンスには必ず「実際に適用された名前」を含めること。**
Blender 側で自動的に連番（`.001`）が付与された場合を、アプリ側が検出できる必要があるためです。

---

## 4. 二段階リネーム

**問題**: `A → B`、`B → C` をこの順で実行すると、1 手目で既存の `B` と衝突し、
Blender が自動的に `B.001` という名前を付けてしまいます。

**解決**: 全対象をいったん衝突しない一時名に変え、そのあと最終名に変えます。

```
Phase 1:  A → __orb_tmp_0__ ,  B → __orb_tmp_1__
Phase 2:  __orb_tmp_0__ → B  ,  __orb_tmp_1__ → C
```

> **Phase 2 の完了前に例外が発生した場合のロールバック手順を定義すること。**
> 中断すると `__orb_tmp_0__` のような一時名がユーザーのファイルに残ります。

---

## 5. エラー

JSON-RPC 2.0 の標準エラーコードに加え、OBP 独自のコードを定義します。

| コード | 名前 | 意味 |
|---|---|---|
| -32700 〜 -32600 | （JSON-RPC 標準） | パースエラー・不正なリクエスト等 |
| （未定義） | `AUTH_REQUIRED` | トークンが未提示・不正 |
| （未定義） | `HANDLE_NOT_FOUND` | ハンドルに対応するデータブロックが存在しない |
| （未定義） | `NOT_EDITABLE` | リンク済みデータ等、変更できない対象 |
| （未定義） | `NAME_CONFLICT` | 同一スコープ内で名前が衝突 |
| （未定義） | `NAME_INVALID` | 空文字・長さ超過 |
| （未定義） | `ROLLBACK_FAILED` | 二段階リネームの巻き戻しに失敗（一時名が残存） |

> **エラーメッセージに絶対パスやファイル名をそのまま含めないこと。** 不具合報告時にユーザーのローカル情報が漏れます。

---

## 6. 実装上の必須事項（Bridge 側）

| # | 事項 |
|---|---|
| 1 | 受信スレッドは Queue に積むだけ。`bpy.*` は `bpy.app.timers` に登録した関数（メインスレッド）でのみ呼ぶ |
| 2 | `undo_push` はバッチ全体の最後に 1 回だけ |
| 3 | 受け付けるのは定義済みメソッド名のみ（ホワイトリスト） |
| 4 | アドオン有効化と同時に自動起動しない。ユーザーが「Start Bridge」を押したときのみ起動する |
