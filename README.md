# Orbiter（Blender アドオンひな形）

Blender **5.2 LTS** 向けの **Extension（拡張機能）形式**による、学習用の最小アドオンのひな形です。
（Extension 形式は Blender 4.2 で導入された仕組みですが、本プロジェクトの対応対象は 5.2 LTS のみです。）
「ボタンを1つ押すとメッセージが出る」だけの構成で、アドオン開発の基本形
（Operator / Panel / register・unregister）を学べます。

## ファイル構成

本リポジトリはモノレポで、アプリ本体（`orbiter_app/`）と Blender アドオン（`orbiter_bridge/`）を
1 つのリポジトリに置いています。

```
orbiter/
├── orbiter_app/                # Orbiter 本体（スタンドアローンアプリ）※ 実装はこれから
│   ├── __main__.py             # 起動口: python -m orbiter_app
│   ├── core/                   # リネームロジック（bpy 非依存）
│   ├── bridge/                 # OBP クライアント
│   ├── models/
│   └── ui/
├── orbiter_bridge/             # Blender アドオン（Orbiter Bridge）
│   ├── blender_manifest.toml   # 拡張機能のメタ情報（名前・バージョン・ライセンスなど）
│   ├── __init__.py             # アドオン本体（Operator + Panel + register/unregister）
│   ├── handlers/               # OBP メソッドの実行係
│   ├── dev_loader.py           # 開発用ブートストラップ（本番 ZIP には含まれない）
│   └── launch_blender.bat      # 開発用起動バッチ（dev_loader.py 経由で Blender を起動）
├── docs/                       # プロトコル仕様・Phase 0 検証チェックリスト
├── AGENTS.md / CLAUDE.md       # AI エージェント向けの指示書
├── orbiter_spec_v0.3.md        # 仕様書
└── README.md                   # このファイル
```

- **blender_manifest.toml**: 旧来の `bl_info` 辞書に代わる設定ファイル。TOML 形式。
- **__init__.py**: 有効化時に `register()`、無効化時に `unregister()` が呼ばれます。
- **dev_loader.py / launch_blender.bat**: 開発時専用。ビルド除外設定により本番 ZIP には入りません。

## 開発中の起動（インストール不要）

**`orbiter_bridge/launch_blender.bat` をダブルクリック**すると、`dev_loader.py` が
`orbiter_bridge` フォルダを正しい Python パッケージとして import して `register()` を
実行した状態で Blender が起動します。ZIP 化もインストールも不要です。

- `__init__.py` を直接 `--python` で実行すると親パッケージが無いため、
  `from . import ...`（相対 import）が失敗します。`dev_loader.py` 経由なら
  複数ファイル構成に育てても問題ありません。
- 本番（ZIP インストール後）は Blender が通常どおり `__init__.py` から起動します。

## インストール手順（Blender 5.2 LTS）

1. `orbiter_bridge` フォルダを ZIP に圧縮します（フォルダを右クリック →「ZIP に圧縮」）。
   ※ リポジトリ全体ではなく、`blender_manifest.toml` が入っているフォルダを圧縮します。
2. Blender を起動し、**Edit > Preferences（設定）> Get Extensions** を開きます。
3. 画面右上の **∨（ドロップダウン）> Install from Disk...** を選びます。
4. 手順1で作った ZIP を選択します。
5. 一覧に **「Orbiter」** が現れるので、チェックを入れて有効化します。

> メモ: 開発中は毎回 ZIP にせず、未圧縮フォルダをローカルのアドオン置き場に直接置く方法もあります。

## 使い方

1. **3D ビューポート**にマウスを置き、**N キー**を押してサイドバー（N パネル）を開きます。
2. **「Orbiter」タブ**を選びます。
3. **「Say Hello」ボタン**を押すと、画面下のステータスバーに
   `Hello from Orbiter` と表示されます。

## 機能を追加するには

`orbiter_bridge/__init__.py` に新しい Operator や Panel クラスを追加し、
末尾の `classes` タプルにそのクラスを加えるだけで、
`register()` / `unregister()` が自動的に処理します。

```python
classes = (
    ORBITER_OT_hello,
    ORBITER_PT_panel,
    # ここに追加したクラスを書き足す
)
```

## ライセンス

MIT License（`LICENSE.md` を参照）。
`blender_manifest.toml` の `maintainer` は各自の名前・メールに書き換えてください。
