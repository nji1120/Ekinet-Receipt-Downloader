# ekinet receipt downloader
えきねっとの領収書を自動でダウンロードするツール

## 使い方
1. `env.py`の作成
    rootに以下の形式で`env.py`を作成
    ```python
    PROFILE_PATH = r"C:\Users\{UserName}\AppData\Local\Microsoft\Edge\User Data"
    PROFILE_NAME = "Default"

    EKINET_URL="https://www.eki-net.com/personal/top/index"
    EKINET_USER_ID="{えきねっとのユーザー名}"
    EKINET_PASSWORD="{えきねっとのパスワード}"

    # 年月の範囲で指定する
    FROM_DATE="2025年7月"
    TO_DATE="2025年8月"

    TMP_DOWNLOAD_DIR=r"C:\Users\{UserName}\Downloads"  # 一時的なダウンロードパス
    DOWNLOAD_DIR=r"C:\Users\{UserName}\Desktop" # 最終的に領収書を保存するパス
    ```

