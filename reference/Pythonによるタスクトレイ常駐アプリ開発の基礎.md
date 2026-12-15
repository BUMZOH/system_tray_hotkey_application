# Pythonによるタスクトレイ常駐アプリ開発の基礎

作成日：2026年12月15日  
対象リポジトリ：`system_tray_hotkey_application`

## 1. はじめに

本資料は、Windows上でPythonアプリをタスクトレイに常駐させ、グローバルホットキーを検知するプログラムの解説書である。今後、設備監視、異常通知、外部スイッチ入力などの常駐アプリを開発する際の基礎資料とする。

今回の実装は Ctrl + Shift + Space を検知するとビープ音を鳴らし、緑色の「HOT」アイコンを表示する。アイコンのメニューから終了できる。添付コードを変更せずに掲載し、応用案は別途説明する。

## 2. 常駐アプリとは

通常のスクリプトは処理を実行して終了する。一方、常駐アプリは起動後もプロセスを維持し、イベントや一定時間の経過を待って必要な処理を実行する。常駐とは自動起動と同義ではない。またWindowsサービスとも異なり、今回のアプリはログオンしたユーザーのデスクトップ上で動作する。

| 用語 | 意味 |
|---|---|
| タスクバー | 起動中のウィンドウや固定したアプリなどを表示する領域 |
| タスクトレイ（通知領域） | 時計付近に常駐アプリ等のアイコンを表示する領域 |
| バックグラウンド処理 | 前面のウィンドウを必要としない処理 |
| グローバルホットキー | アプリにフォーカスがなくても検知できるキー操作 |
| プロセス | OS上で実行中のプログラムの単位 |
| イベント | キー操作やメニュー選択など、処理を開始するきっかけ |

今回のアプリは通常のメインウィンドウを持たず、通知領域を操作窓口にする。Windowsの設定によってアイコンは隠しアイコン領域に表示される。

## 3. 全体構成

```text
run.bat
  └─ 仮想環境の pythonw.exe
       └─ main.pyw
            ├─ keyboard：キー操作の検知
            ├─ pystray：アイコンとメニュー、イベントループ
            ├─ Pillow：アイコン画像の生成
            └─ winsound：ビープ音
```

推奨フォルダ構成（添付されたファイル以外は運用上の提案）：

```text
system_tray_hotkey_application/
├── main.pyw
├── run.bat
├── requirements.txt
├── README.md
├── .gitignore
└── .venv/                 # ローカルの仮想環境
```

## 4. 使用ライブラリ

| ライブラリ | 役割 | インストール |
|---|---|---|
| keyboard | グローバルなキー操作の検知 | pip install keyboard |
| pystray | タスクトレイアイコンとメニュー | pip install pystray |
| Pillow（PIL） | 画像生成、描画、フォント | pip install pillow |
| winsound | Windowsの音声出力 | Python標準ライブラリ |

Pillowはインストール名とimport名が異なる。`Image`は画像、`ImageDraw`は描画、`ImageFont`はフォントを扱う。winsoundを使用するため、このコードはWindows向けである。

## 5. main.pyw 全文

```python
import keyboard
import pystray
import winsound
from PIL import Image, ImageDraw, ImageFont


# --------------------------------------------------
# Settings
# --------------------------------------------------
# 以下を参考にしてホットキーを設定する
#   HOTKEY = "f12"
#   HOTKEY = "f13"
#   HOTKEY = "ctrl+shift+space"
#   HOTKEY = "windows+space"
HOTKEY = "ctrl+shift+space"


# --------------------------------------------------
# ホットキー検知時の処理
# --------------------------------------------------
def on_hotkey():
    winsound.Beep(1000, 200)


# --------------------------------------------------
# アイコン作成
# --------------------------------------------------
def create_icon():
    image = Image.new("RGB", (64, 64), "green")
    draw = ImageDraw.Draw(image)

    font = ImageFont.truetype("arialbd.ttf", 32)

    draw.text(
        (32, 32),
        "HOT",
        fill="white",
        font=font,
        anchor="mm",
    )

    return image


# --------------------------------------------------
# アプリ終了
# --------------------------------------------------
def on_exit(icon, item):
    keyboard.unhook_all()
    icon.stop()


# --------------------------------------------------
# メイン処理
# --------------------------------------------------
def main():
    keyboard.add_hotkey(HOTKEY, on_hotkey)

    icon = pystray.Icon(
        name="hotkey_monitor",
        icon=create_icon(),
        title=f"{HOTKEY.upper()} 監視中",
        menu=pystray.Menu(
            pystray.MenuItem("終了", on_exit),
        ),
    )

    icon.run()


if __name__ == "__main__":
    main()
```

## 6. Settingsセクション

```python
HOTKEY = "ctrl+shift+space"
```

設定を冒頭に集約すると、処理本体を変更せずにホットキーを変更できる。大文字の変数名は定数として扱う慣習であり、Pythonが再代入を禁止するわけではない。

| キー | 設定値 |
|---|---|
| F12 | `"f12"` |
| F13 | `"f13"` |
| Ctrl + Shift + Space | `"ctrl+shift+space"` |
| Windows + Space | `"windows+space"` |
| Ctrl + Alt + A | `"ctrl+alt+a"` |

`+` は同時押しを表す。Windows + Space は入力言語切替などと競合するため、登録できてもOS側の動作が同時に発生する場合がある。今回のコードはキー操作を抑止する設定をしていない。設定変更後はアプリを終了して再起動する。

## 7. グローバルホットキーの仕組み

```python
keyboard.add_hotkey(HOTKEY, on_hotkey)
```

keyboardはWindowsのキーボードイベントを監視し、指定した組み合わせを検知すると登録した関数を呼び出す。通常のGUIのキーイベントはウィンドウのフォーカスに依存するが、グローバルホットキーは他のアプリを操作しているときにも検知できる。ただしロック画面やセキュアデスクトップ等まで検知できるという意味ではない。

`on_hotkey` は関数そのものを渡している。`on_hotkey()` と書くと登録時点で関数を実行してしまう。イベント発生時に呼び出される関数をコールバック関数という。

```text
キー操作 → keyboardが検知 → on_hotkey() → ビープ音
```

keyboardのコールバックは非同期に別スレッドで実行される。今回のような短い音声処理は直接実行できるが、TkinterなどのGUIを更新する場合はメインスレッドに処理を渡す設計が必要になる。例えば queue.Queue と after を組み合わせる。長時間の通信処理や連続入力では重複実行にも注意する。

## 8. ビープ音

```python
def on_hotkey():
    winsound.Beep(1000, 200)
```

第1引数は周波数（Hz）、第2引数は継続時間（ミリ秒）。1000Hzの音を200ms鳴らす。Beepは音が終了するまで呼び出したスレッドを待機させる。音量や出力可否は環境に依存する。

今回は入力検知の確認が目的なので、処理を音だけに限定している。将来的にはこの関数を異常通知や入力受付処理に置き換えられる。

## 9. アイコン生成の基礎

### 9.1 画像の作成

```python
image = Image.new("RGB", (64, 64), "green")
draw = ImageDraw.Draw(image)
```

RGBは赤・緑・青の3成分で色を表す方式である。64×64ピクセルの緑色の画像をメモリ上に生成する。外部のPNGやICOファイルを用意する必要はない。ImageDraw.Drawはこの画像に文字や図形を描くためのオブジェクトを作る。

### 9.2 フォント

```python
font = ImageFont.truetype("arialbd.ttf", 32)
```

arialbd.ttfはArialの太字フォントで、32はピクセル単位のフォントサイズである。実際の文字の高さや幅は文字とフォントに依存する。フォントが見つからなければOSErrorが発生する場合がある。対象PCにフォントがあることを確認する。

### 9.3 文字描画と座標

```python
draw.text(
    (32, 32),
    "HOT",
    fill="white",
    font=font,
    anchor="mm",
)
```

画像座標は左上が原点で、右方向にX、下方向にYが増える。`anchor="mm"` は横方向と縦方向の中央を基準に文字を配置する指定である。

```text
(0,0) ┌─────────────┐ → X
      │             │
      │     HOT     │ 中心付近 (32,32)
      │             │
      └─────────────┘
      ↓ Y
```

`fill` は文字色、`font` は使用するフォント。最後の `return image` で生成した画像を呼び出し元へ返す。

### 9.4 元画像と表示サイズ

64×64は最大サイズではない。128×128や256×256も作成できるが、Windowsの通知領域では表示領域に合わせて縮小される。実際の表示サイズはDPI等に依存する。元画像を大きくしても表示面積は増えない。

今回の64×64、Arial Bold 32px、白文字、単色背景はシンプルなアイコンの出発点として適している。長い文字ははみ出す可能性があるため、HOT、PLC、DB、ALMなど短い略称を使う。必要に応じて `draw.textbbox()` で文字の範囲を測定できる。

## 10. pystrayとイベントループ

```python
icon = pystray.Icon(
    name="hotkey_monitor",
    icon=create_icon(),
    title=f"{HOTKEY.upper()} 監視中",
    menu=pystray.Menu(
        pystray.MenuItem("終了", on_exit),
    ),
)
icon.run()
```

| 引数 | 意味 |
|---|---|
| name | アイコンの内部識別名 |
| icon | 表示するPillow画像 |
| title | マウスを重ねたときなどの説明文字 |
| menu | 操作用メニュー |

`HOTKEY.upper()` は文字列を大文字にする。f文字列で設定値をタイトルに埋め込む。アイコンのHOTは固定文字なので、長いホットキー名に変更してもアイコンの文字は変わらない。

`icon.run()` はイベントループを開始し、終了まで呼び出し元をブロックする。常駐アプリが終了せず待機できる中心部分である。独自の無限ループや `keyboard.wait()` を追加する必要はない。keyboardの監視処理とpystrayのイベント処理が並行して動作する。

## 11. 終了処理

```python
def on_exit(icon, item):
    keyboard.unhook_all()
    icon.stop()
```

メニュー選択時、pystrayからアイコンとメニュー項目が渡される。itemは今回は使わないが、コールバックの引数として受け取っている。

`keyboard.unhook_all()` はkeyboardが登録したフックやホットキーを解除する。`icon.stop()` はイベントループを停止する。runから戻り、mainが終了することで通常はプロセスも終了する。別の非デーモンスレッドを追加した場合はその終了管理も必要になる。

複数の機能を同じプロセスに追加する場合は、登録時の戻り値を保存して `keyboard.remove_hotkey()` で個別解除する設計も考えられる。現行コードは単機能なので一括解除としている。

## 12. main関数と起動順序

```python
if __name__ == "__main__":
    main()
```

直接実行された場合だけmainを呼び出す定番の記述である。関数定義だけでは処理本体は実行されない。

```text
起動
  ↓
ライブラリ読み込み・設定・関数定義
  ↓
main() → ホットキー登録
  ↓
アイコン生成・メニュー設定
  ↓
icon.run() ── キー操作 → ビープ音（別スレッド）
  ↓ 終了メニュー
フック解除・アイコン停止
  ↓
プロセス終了
```

## 13. .py と .pyw、python.exe と pythonw.exe

| 項目 | 意味 |
|---|---|
| .py | 一般的なPythonソースファイル |
| .pyw | Windowsでコンソールなしの起動に使われる拡張子 |
| python.exe | コンソール用Python実行ファイル |
| pythonw.exe | コンソールを新規作成しないWindows GUI用Python実行ファイル |

.pyと.pywのPython文法は同じ。実際のコンソールの有無は起動方法にも依存する。例えばpython.exeで.pywを実行すればコンソールから確認できる。pythonw.exeでは標準出力・標準エラーが利用できない場合があるため、printや例外表示に頼る運用は避ける。

開発時はVS Codeのターミナルで `python main.pyw` と実行してもよい。拡張子を.pyに変更する方法もあるが必須ではない。配布時はpythonw.exeで起動する。

## 14. run.bat 全文

```bat
@echo off

REM Launcher for .pyw applications
REM Runs the application without a persistent console window

REM Move current directory
cd /d "%~dp0"

REM Run application without console
start "" ".venv\Scripts\pythonw.exe" main.pyw
```

### 14.1 @echo off と REM

`echo off` はバッチの各命令の表示を抑制する。先頭の@はその命令自身の表示も抑制する。REMはコメントであり実行処理ではない。echo offだけでコンソールウィンドウが非表示になるわけではない。

### 14.2 作業ディレクトリの移動

```bat
cd /d "%~dp0"
```

`%0` はバッチ自身、`~d` はドライブ、`~p` はパスを取り出す修飾子である。`%~dp0` はバッチが置かれたフォルダを表す。`/d` によりドライブも切り替えられる。引用符は空白を含むパスへの対応である。

これにより、どこからバッチを起動しても相対パス `.venv\Scripts\pythonw.exe` と `main.pyw` をバッチのフォルダ基準で解決できる。

### 14.3 startによる起動

```bat
start "" ".venv\Scripts\pythonw.exe" main.pyw
```

`start` は別プロセスを起動する。最初の空文字 `""` はウィンドウタイトル用であり、引用符付き実行ファイルパスがタイトルと誤認されるのを防ぐ。次が仮想環境内のPython実行ファイル、最後が実行対象である。

仮想環境をactivateしなくても、その環境の実行ファイルを直接指定すれば利用できる。バッチは通常、アプリの終了を待たずに終了する。バッチ起動時にコンソールが一瞬表示される場合はあるが、アプリ自身のコンソールは残らない。完全に一瞬も表示させたくない場合はpythonw.exeを直接起動するショートカットなどを検討する。

`start` が成功してもPythonアプリの初期化成功を保証するわけではない。起動後の例外はバッチの終了コードだけでは判断できない。

## 15. 環境構築と実行手順

WindowsのPowerShellでプロジェクトフォルダを開く。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install keyboard pystray pillow
```

開発時の実行：

```powershell
.\.venv\Scripts\python.exe main.pyw
```

通常運用時はrun.batをダブルクリックする。仮想環境を含めて別PCへそのままコピーするより、対象PCで仮想環境を再構築する方が確実である。

requirements.txtの最小構成例（バージョンは未指定）：

```text
keyboard
pystray
Pillow
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

実際に動作確認した環境を固定したい場合はpip freezeでバージョンを記録する。Gitには通常.venvを登録しない。

## 16. 動作確認とトラブル対策

- [ ] 起動後にHOTアイコンが表示される（隠しアイコンも確認）
- [ ] Ctrl + Shift + Space で音が鳴る
- [ ] 他のアプリにフォーカスがあっても検知できる
- [ ] タイトルに設定したホットキーが表示される
- [ ] 終了メニューでアイコンが消え、音も鳴らなくなる
- [ ] タスクマネージャーで対象プロセスが終了したことを確認する
- [ ] run.bat起動時にコンソールが残らない

| 症状 | 確認事項 |
|---|---|
| 起動しない | python.exeで実行し例外を確認、仮想環境・依存ライブラリを確認 |
| アイコンがない | 隠しアイコン領域、フォントの有無、起動時例外 |
| 音が鳴らない | ホットキーの競合、音声出力設定、対象デスクトップ |
| 音が複数回鳴る | 二重起動、キーリピート、重複登録 |
| 終了できない | 追加したスレッドや処理の停止条件 |

現行コードには二重起動防止、ファイルログ、例外時の確実な後始末は実装されていない。長期運用時は必要に応じて追加する。例えばloggingで起動・終了・例外をファイルに記録し、ログの肥大化を防ぐためローテーションを検討する。

## 17. 今後の応用と開発方針

今回の構成を基本に、ホットキー検知時の処理を変更して利用できる。

| 用途 | 追加・変更する処理 |
|---|---|
| USBフットスイッチ入力 | HOTKEYをF13などに変更 |
| 異常通知の確認 | 通知確認フラグの更新 |
| PLC通信 | 通信処理とタイムアウト、失敗時の処理 |
| 設備監視 | 定期監視用ワーカーと停止処理 |
| Tkinterとの連携 | queue.QueueでGUIスレッドへ通知 |

長時間処理はコールバック内に詰め込まず、必要に応じてキューやワーカーへ渡す。終了時はワーカーも停止させる。ホットキーによる通知停止は安全装置や非常停止の代替にしない。

Windowsログオン時に自動起動させる場合はスタートアップフォルダやタスクスケジューラを別途設定する。現行コードだけでは自動起動しない。

設定が増えたらアイコン文字、背景色、フォントサイズなどもSettingsに集約できる。ただし現行の単純なコードに不要な抽象化を加える必要はない。

## 18. まとめ

常駐アプリ開発の基本は、イベントを待つ仕組み、イベント発生時の処理、ユーザーの操作窓口、確実な終了処理、コンソールを残さない起動方法である。

今回の実装ではkeyboard、pystray、Pillow、winsoundを組み合わせることで、短いコードでこれらの基本を実現している。開発時はpython.exeでエラーを確認し、運用時はrun.batから仮想環境のpythonw.exeを起動する方針とする。

本資料は添付されたmain.pywとrun.batを基に作成した。基礎解説、環境構築手順、応用案は補足として追加したものであり、添付コードそのものには変更を加えていない。今回の資料作成時にはWindows上での再実行検証は行っていない。
