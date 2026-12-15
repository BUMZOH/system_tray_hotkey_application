# system_tray_hotkey_application

Pythonによるタスクトレイ常駐型のグローバルホットキー検知アプリです。
Windows向けの常駐アプリ開発のひな形としても利用できます。

## 主な機能

- 他のアプリを操作しているときでもホットキーを検知
- ホットキーを検知するとビープ音を鳴らす
- タスクトレイに緑色の「HOT」アイコンを表示
- コンソールウィンドウを表示せずに常駐
- アイコンの右クリックメニューから終了

## 動作環境

- Windows
- Python 3

## ファイル構成

```text
system_tray_hotkey_application/
├── main.pyw    # メインプログラム
├── run.bat     # 起動用バッチファイル
└── README.md   # 本資料
```

## セットアップ

リポジトリのフォルダで以下のコマンドを実行します。

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install keyboard pystray Pillow
```

`winsound` はWindows版Pythonの標準ライブラリのため、追加インストールは不要です。

## 起動方法

`run.bat` をダブルクリックします。
仮想環境内の `pythonw.exe` を使用して `main.pyw` を起動するため、コンソールを常時表示せずに動作します。

タスクトレイに「HOT」アイコンが表示されます。見つからない場合は、隠れているインジケーターを確認してください。

## ホットキーの設定

`main.pyw` の Settings セクションで変更します。

```python
HOTKEY = "ctrl+shift+space"
```

設定例：

| ホットキー | 設定値 |
| --- | --- |
| F12 | `"f12"` |
| F13 | `"f13"` |
| Ctrl + Shift + Space | `"ctrl+shift+space"` |
| Windows + Space | `"windows+space"` |

設定変更後はアプリを再起動してください。Windowsや他のアプリのショートカットと重複しないキーを推奨します。

## 終了方法

タスクトレイの「HOT」アイコンを右クリックし、「終了」を選択します。

## 他のアプリへの応用

`on_hotkey()` を変更することで、ホットキー検知時に任意の処理を実行できます。

```python
def on_hotkey():
    winsound.Beep(1000, 200)
```

アイコンの文字や背景色は `create_icon()` で変更できます。

開発中にエラーを確認する場合は、コンソールから以下のコマンドで起動します。

```powershell
.venv\Scripts\python.exe main.pyw
```
