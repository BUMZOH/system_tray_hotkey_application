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