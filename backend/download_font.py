#!/usr/bin/env python3
"""
下載 Noto Sans TC 繁體中文字型

使用方法:
    python download_font.py
"""

import urllib.request
import os

FONT_URL = "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/TraditionalChinese/NotoSansTC-Regular.otf"
FONT_DIR = "./static/fonts"
FONT_PATH = os.path.join(FONT_DIR, "NotoSansTC-Regular.ttf")


def download_font():
    """下載繁體中文字型"""

    # 建立目錄
    os.makedirs(FONT_DIR, exist_ok=True)

    if os.path.exists(FONT_PATH):
        print(f"✓ 字型已存在: {FONT_PATH}")
        return

    print(f"正在下載繁體中文字型...")
    print(f"來源: {FONT_URL}")

    try:
        urllib.request.urlretrieve(FONT_URL, FONT_PATH)
        print(f"✓ 字型下載成功: {FONT_PATH}")
    except Exception as e:
        print(f"✗ 下載失敗: {e}")
        print("請手動下載 Noto Sans TC 字型並放置於 static/fonts/ 目錄")


if __name__ == "__main__":
    download_font()
