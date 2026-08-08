# AGENTS.md — Orbiter プロジェクト エージェント指示書

このファイルは Orbiter リポジトリで作業するすべての AI エージェント（Codex / Claude Code 等）が
最初に読む、**プロジェクト固有**の指示書です。
グローバル設定（`~/.codex/AGENTS.md` / `~/.claude/CLAUDE.md`）を置き換えるものではなく、**追加**して適用されます。

---

## 0. 最優先の 3 原則

この 3 つは他のどの指示よりも優先されます。判断に迷った場合は必ず作業を止めて確認してください。

1. **未検証の前提の上にコードを書かない。** Phase 0（§8）が未完了です。特に V3（ボーンリネーム時の参照追従）は、
   誤るとユーザーのリグを**エラーを出さずに静かに破壊**します。
2. **`bpy` をメインスレッド以外から呼ばない。** `bpy` はスレッドセーフではなく、違反すると Blender がクラッシュします。
3. **外部ネットワークに出ない。** 本アプリは通信先を `127.0.0.1` に限定します。テレメトリ・更新確認も実装しません。

---

## 1. プロジェクト概要

**Orbiter** = Blender のコンパニオンアプリ。Blender の外側で動くスタンドアローンアプリから、
GUI で開いている `.blend` ファイル内のデータブロックを一括リネームします。

| 呼称 | 実体 | 役割 |
|---|---|---|
| **Orbiter** | スタンドアローンアプリ | UI とリネームロジックを持つ本体 |
| **Orbiter Bridge** | Blender 側の最小アドオン | 通信の受け口。**判断を持たない実行係** |
| **OBP** | Orbiter Bridge Protocol | 両者をつなぐ JSON-RPC 2.0 ベースのプロトコル |

**なぜこの構造なのか**: GUI の Blender はファイルを開いた時点で内容をメモリに読み込んでおり、
ディスク上のファイルとは独立しています。別プロセスからファイルを書き換えても GUI 側は気付かず、
**ユーザーが保存した瞬間に古い状態で上書きされて変更が消滅**します。
そのため「GUI の Blender 本人に実行させる」以外に安全な手段がありません。

### 正となる文書

| 文書 | 役割 |
|---|---|
| `orbiter_spec_v0.3.md` | **仕様の正**。設計判断はここが根拠 |
| `docs/obp.md` | **プロトコルの正**。OBP のメソッド・エラーコードはここを唯一の参照先とする |
| `docs/phase0_checklist.md` | 実機検証の結果記録 |

仕様に反する実装が必要になった場合は、**コードより先に仕様書を更新**してください。

---

## 2. 現在のステータス

- **フェーズ: Phase 0（実機検証）— 未着手**
- **実装済みのもの: Hello World のテンプレートのみ**（`ORBITER_OT_hello` / `ORBITER_PT_panel`）。
  Bridge のサーバもリネームエンジンもまだ存在しません。
- 仕様書は Draft v0.3。未決事項が §12 に 9 件残っています。

---

## 3. ディレクトリ構成

本リポジトリは **モノレポ**（1 つのリポジトリにアプリとアドオンの両方を置く方式）です。
OBP の変更はアプリと Bridge の両方に同時に影響するため、1 コミットで両側を変更できる形を採ります。

### 現在の構成

`(*)` が付いた行はまだ存在しないファイルです（配置予定地）。

```
orbiter/                          # repository root
├── orbiter_app/                  # standalone app (Python package)
│   ├── __init__.py
│   ├── __main__.py               # entry point: python -m orbiter_app
│   ├── core/                     # MUST NOT import bpy
│   │   ├── __init__.py
│   │   ├── rules/__init__.py
│   │   ├── rename_engine.py      (*) applies the rule pipeline
│   │   ├── collision.py          (*) two-phase rename planner
│   │   └── config.py             (*) per-OS config dir resolution
│   ├── bridge/__init__.py        # OBP *client*
│   ├── models/__init__.py
│   └── ui/__init__.py
├── orbiter_bridge/               # Blender add-on (Orbiter Bridge)
│   ├── __init__.py               # add-on entry: register / unregister
│   ├── blender_manifest.toml
│   ├── handlers/__init__.py      # whitelisted OBP methods
│   ├── server.py                 (*) receive-only thread
│   ├── dispatcher.py             (*) queue + bpy.app.timers marshalling
│   ├── ui_panel.py               (*) Start / Stop Bridge
│   ├── dev_loader.py             # dev only — excluded from the built zip
│   └── launch_blender.bat        # dev only — excluded from the built zip
├── docs/
│   ├── obp.md                    # protocol — single source of truth
│   └── phase0_checklist.md
├── tests/                        (*) unit tests for orbiter_app.core
├── AGENTS.md
├── CLAUDE.md
├── README.md
├── LICENSE.md
└── orbiter_spec_v0.3.md
```

### 配置のルール

| 置くもの | 置き場所 |
|---|---|
| Blender API（`bpy`）を使うコード | `orbiter_bridge/` のみ |
| リネームの判断ロジック | `orbiter_app/core/` のみ（`bpy` の import 禁止） |
| OBP のメッセージ定義の変更 | `docs/obp.md` を先に更新し、`orbiter_app/bridge/` と `orbiter_bridge/handlers/` を**同じコミットで**変更する |
| UI ツールキットに依存するコード | `orbiter_app/ui/` のみ |

依存の向きは一方通行です。`ui → core` は可、**`core → ui` は不可**。
これが「UI ツールキットを入れずに `core` の単体テストを回せる」状態を保っています。

> **注意**: 仕様書 `orbiter_spec_v0.3.md` §10 は分割リポジトリ前提の古い構成を記載しています。
> ディレクトリに関しては**この節が正**です（仕様書は v0.4 で追従させる）。

---

## 4. 対象環境

| 項目 | 値 | 備考 |
|---|---|---|
| Blender | **5.2 LTS のみ** | 他バージョンへの後方互換コードは書かない |
| OS | Windows / macOS / Linux | パス操作は必ず `pathlib` を使い、区切り文字をハードコードしない |
| Python (Bridge) | Blender 5.2 内蔵の 3.13 系 | **pip での追加インストールを前提にしない** |
| Python (App) | 3.13 系 | Bridge と同系列なので構文差を気にしなくてよい |
| 配布 | GitHub Releases 等での一般公開 | 第三者がコード全体を読み切れる規模を維持する |

> **Bridge に外部ライブラリを追加してはいけません。** 利用者に `pip install` を要求しないことが公開の実質的な必須条件です。
> Bridge は Python 標準ライブラリのみで実装してください（WebSocket が使えるかは Phase 0 の V9 で検証）。

---

## 5. 言語とスタイルの規約

| 対象 | 言語 |
|---|---|
| コード・識別子・**コード内コメント**・docstring | **英語** |
| コミットメッセージ | **英語** |
| ドキュメント（`docs/`・仕様書・README）・チャット応答 | **日本語** |

### Blender 側の命名規約

Blender が要求する命名パターンです。従わないと登録時にエラーになります。

| 種別 | 形式 | 例 |
|---|---|---|
| Operator クラス | `ORBITER_OT_<name>` | `ORBITER_OT_start_bridge` |
| Panel クラス | `ORBITER_PT_<name>` | `ORBITER_PT_bridge` |
| `bl_idname`（Operator） | `orbiter.<name>` | `orbiter.start_bridge` |

- **`bl_info` 辞書は書かない。** 本アドオンは Extension 形式で、メタ情報は `blender_manifest.toml` にあります。
  `bl_info` を併記すると Blender が警告を出します。

### `blender_manifest.toml` の制約（Blender 5.2 で実測確認済み）

| フィールド | 制約 | 備考 |
|---|---|---|
| `id` | **Python の識別子として有効な文字のみ**（英数字と `_`）。ドット・ハイフンは不可 | installed 時に `bl_ext.<repo>.<id>` の一部になるため。フォルダ名と一致させる |
| `tagline` | **必須**。64 文字以内。**末尾に句読点を置けない** | 省略すると `missing "tagline"` で検証失敗 |
| `maintainer` | **必須**。ただしメールアドレスは任意で、**名前だけでも有効** | 省略すると `missing "maintainer"` で検証失敗 |
| `schema_version` | マニフェスト書式のバージョン。`version` とは別物 | 一括置換で巻き込まないよう注意 |

> **仕様書 §1.3 の `com.aseaki.orbiter.bridge` は `id` に使えません。**
> あれは macOS のバンドル ID と同じ逆ドメイン形式で、スタンドアローンアプリ側の識別子としては妥当ですが、
> Blender の `id` に入れると `Not a valid Python identifier` で弾かれます（実測確認済み）。

変更したら必ず検証コマンドを通すこと。

```
blender --command extension validate orbiter_bridge
```
- 新しい Operator / Panel を追加したら、`orbiter_bridge/__init__.py` 末尾の `classes` タプルに必ず加えること
  （`register()` / `unregister()` がそこを走査します）。

---

## 6. コミット規約（Conventional Commits）

`<type>(<scope>): <subject>` の形式。subject は英語・命令形・小文字始まり・末尾ピリオドなし。

| type | 用途 |
|---|---|
| `feat` | 機能追加 |
| `fix` | バグ修正 |
| `docs` | ドキュメントのみの変更 |
| `refactor` | 挙動を変えない内部改善 |
| `test` | テストの追加・修正 |
| `chore` | ビルド・設定・雑務 |

scope は `app` / `bridge` / `obp` / `docs` のいずれかを推奨。

```
feat(bridge): add queue-based dispatcher for main-thread marshalling
fix(app): prevent regex mode from matching literal dots in datablock names
docs(obp): define error codes for rename_batch
```

---

## 7. 絶対禁止事項

これらは「よくない書き方」ではなく、**クラッシュ・データ破損・セキュリティ事故に直結する**項目です。

| # | 禁止事項 | 理由 |
|---|---|---|
| 1 | 受信スレッドから `bpy.*` を呼ぶ | `bpy` はスレッドセーフではなく **Blender がクラッシュ**する。必ず `Queue` に積み、`bpy.app.timers` に登録した関数（メインスレッド）で処理する |
| 2 | 任意の Python 文字列を `exec` / `eval` する RPC メソッドを作る | 事実上のバックドアになる。受け付けるのは**定義済みメソッド名のホワイトリストのみ** |
| 3 | `0.0.0.0` や LAN アドレスへの bind | 外部からローカルの Blender を操作可能にしてしまう。**`127.0.0.1` のみ** |
| 4 | トークン認証の省略 | `127.0.0.1` に限定しても**同一 PC 上の他プロセス（ブラウザ上のスクリプト含む）からは接続可能** |
| 5 | `orbiter_app/core/` 配下で `bpy` を import する | リネームエンジンを Blender 非依存に保つことで、Blender 起動なしの単体テストとリアルタイムプレビューが成立している |
| 6 | 外部への通信・テレメトリ・自動更新チェックの実装 | 本プロジェクトの明示的な設計方針 |
| 7 | 絶対パスやファイル名をそのままログ・エラー出力に含める | 不具合報告時にユーザーのローカル情報が漏れる。パスをマスクする出力モードを設ける |
| 8 | Bridge のアドオン有効化と同時にサーバを自動起動する | 未使用時にポートが開き続ける。**ユーザーが「Start Bridge」を押したときのみ**起動する |
| 9 | データブロックの**名前**をハンドル（識別子）に使う | リネームツールでは名前そのものが変化するため、途中で対象を見失う。`ID.session_uid` ベースの `<TYPE>:<uid>[:<index>]` を使う |
| 10 | リネームごとに `undo_push` を呼ぶ | Ctrl+Z を何十回も押す羽目になる。**バッチ全体の最後に 1 回だけ**呼ぶ |
| 11 | 正規表現モードを既定 ON にする | Blender の名前には `Cube.001` のようにドットが日常的に含まれ、`.` が任意 1 文字にマッチして誤爆する。**既定は OFF**、リテラルモードを必ず併設 |
| 12 | ユーザーの `.blend` ファイルに対する破壊的操作を検証なしに実行する | 適用前プレビューとドライランを必ず経由させる |

---

## 8. Phase 0（実機検証）— 実装前に必ず確認

以下は**まだ実機で確認されていない前提**です。これらに依存する実装は書かないでください。
検証結果は `docs/phase0_checklist.md` に記録します。

| # | 未検証の前提 | これに依存する実装 |
|---|---|---|
| V1 | `bpy.app.timers` でのキュー処理が安定動作するか | Bridge 全体 |
| V2 | Blender 5.2 での `session_uid` の正確な属性名（過去に `session_uuid` と揺れた経緯あり） | ハンドル設計 |
| V3 | **ボーンのリネームで Vertex Group / F-Curve が自動追従するか**（UI 操作と Python API で差があるか） | **リグ破壊の危険。最優先** |
| V4 | ボーンのリネームが Object Mode で可能か、Edit Mode が必要か | Bridge のハンドラ |
| V5 | Shape Key / Bone の複合キーハンドルが実用に耐えるか | UI 設計 |
| V6 | データブロック名の最大長 | 適用前チェック |
| V7 | `undo_push` でバッチ全体が 1 手で戻るか | UX の根幹 |
| V8 | 数百件の一括リネームの所要時間 | UI のブロッキング判断 |
| V9 | **Blender 内蔵 Python で WebSocket が使えるか** | Transport 選定（不可なら標準 `socket` + JSON Lines） |
| V10 | 3 OS それぞれで Bridge がポートを開けるか | 配布可否 |

---

## 9. 開発ワークフロー

アドオンの動作確認は **ZIP 化もインストールも不要**です。

1. `orbiter_bridge/launch_blender.bat` を実行する
2. `dev_loader.py` が `orbiter_bridge` フォルダを正しい Python パッケージとして import し、
   `register()` を実行した状態で Blender が起動する

`dev_loader.py` はフォルダ名をそのままパッケージ名として使うため、**`orbiter_bridge` フォルダをリネームすると
import 名も変わります**。改名する場合は `blender_manifest.toml` の `id` との整合も確認すること。

アプリ側の起動確認はリポジトリ直下で以下を実行します（現状はプレースホルダの出力のみ）。

```
python -m orbiter_app
```

**なぜ `__init__.py` を直接 `--python` に渡さないのか**: Blender は `--python` に渡されたファイルを
`__main__` モジュールとして実行するため、親パッケージが存在せず `from . import ...`（相対 import）が失敗します。
`dev_loader.py` 経由なら複数ファイル構成に育てても動きます。

---

## 10. エージェントの役割分担

| 役割 | 担当 |
|---|---|
| 仕様策定・設計・計画・レビュー | **Claude** |
| 実装・コードレビュー | **Codex**（Claude から CodexMCP 経由で依頼） |

Claude は Codex の成果物を検証し、エラーや参照漏れを見つけたら Codex に差し戻して修正を依頼します。

---

## 11. 実行前にユーザーの承認が必要な操作

- `git push` / リモートリポジトリの追加（`.claude/settings.json` で**ブロック済み**）
- 外部ネットワークへのアクセス全般
- このリポジトリ外のファイル・フォルダの作成・変更・削除
- `blender_manifest.toml` の `maintainer` への実名・メールアドレスの記入（公開リポジトリに永久に残るため）
- `orbiter_app/` `orbiter_bridge/` のリネームや、パッケージ構成の変更

---

## 12. 既知の未整備箇所

新規に着手する前に、これらが未修正であることを前提としてください。

| ファイル | 内容 |
|---|---|
| `orbiter_bridge/blender_manifest.toml` | `maintainer = "TBD"` のまま。**一般公開の前に必ず実際の値へ差し替えること**（§11 のとおり要ユーザー承認） |
| `orbiter_bridge/blender_manifest.toml` | `name` / `tagline` がひな形時代の文言（`"Orbiter"` / `"A minimal starter template ..."`）のまま。Bridge の実装時に実態へ合わせる |
| `README.md` | Orbiter ではなく「学習用テンプレート」の説明のまま。全面書き換えが必要 |
| `orbiter_spec_v0.3.md` §12 | 未決事項 Q1〜Q9 が未解決 |
| リポジトリ全体 | **コミット 0 件**。バージョン管理の安全網がまだ無い |
