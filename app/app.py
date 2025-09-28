from pathlib import Path
ROOT_DIR = Path(__file__).parent.parent
import sys
sys.path.append(str(ROOT_DIR))

import pandas as pd
from selenium.webdriver.remote.webelement import WebElement
import time
from datetime import datetime
import os

from src.web_auto_driver import WebAutoDriver
from src.ekinet_driver import EkinetDriver
from src.cmd_decorator import CmdDecorator
from env import *


def make_result_dir():

    result_dir = ROOT_DIR / f"output/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    if not os.path.exists(result_dir):
        os.makedirs(result_dir)
    return result_dir


def main():

    # ------------------------------ 行き/帰り判定 ---------------------------------- #
    to_list_df = pd.read_csv(Path(__file__).parent / "to_list.csv")
    to_list_df = to_list_df.set_index("to_station")
    def get_from_to_label(to_station_name:str):
        is_to = to_station_name in to_list_df.index
        label = "行き" if is_to else "帰り"
        return label
    

    # ------------------------------ 結果ディレクトリの作成 ---------------------------------- #
    result_dir = make_result_dir()


    # ------------------------------ ロジック開始 ---------------------------------- #
    # driverの初期化
    driver = WebAutoDriver(PROFILE_PATH, PROFILE_NAME)

    # ロジックの初期化
    ekinet_driver = EkinetDriver(driver, EKINET_URL)

    # ログイン
    ekinet_driver.login(EKINET_USER_ID, EKINET_PASSWORD)

    # セキュリティ認証が必要な場合は、認証を行う
    is_print_security_auth = False
    while ekinet_driver.is_security_auth():
        if not is_print_security_auth:
            print(f"{CmdDecorator.RED}{CmdDecorator.BOLD}セキュリティ認証を行ってください...{CmdDecorator.END}")
            is_print_security_auth = True
        time.sleep(1)

    # 履歴ページへ移動
    ekinet_driver.move_to_history_page()

    # 日付範囲を設定
    ekinet_driver.set_history_date_term(FROM_DATE, TO_DATE)


    start_time = time.time()
    max_time = 20 * 60 #[s]

    try:
        while (time.time() - start_time) < max_time:

            # 履歴リストのサイズを取得
            history_list_size = len(ekinet_driver.get_history_list())

            for i in range(history_list_size):
                history_element:WebElement = ekinet_driver.get_history_list()[i]
                # print(history_element.text)


                refund_str=""
                if ekinet_driver.is_refund(history_element):
                    # print(f"{CmdDecorator.YELLOW}{CmdDecorator.BOLD}refund:{CmdDecorator.END}\n{history_element.text}")
                    refund_str = "_払戻済"

                history_id = ekinet_driver.get_history_id(history_element)
                date_str=ekinet_driver.get_history_date(history_element)
                from_station_name, to_station_name = ekinet_driver.get_from_to_station_name(history_element)
                new_file_name = f"{date_str}_{get_from_to_label(to_station_name)}{refund_str}_from{from_station_name}_to{to_station_name}_{history_id}.pdf"

                ekinet_driver.download_receipt(history_element)
                download_file_path = ekinet_driver.get_latest_download_file_path(DOWNLOAD_DIR)

                ekinet_driver.rename_receipt(download_file_path, result_dir, new_file_name)

                ekinet_driver.web_driver.back() # 履歴ページに戻る
                
                print(f"{CmdDecorator.GREEN}{CmdDecorator.BOLD}download success:{CmdDecorator.END} {new_file_name}")

            if ekinet_driver.is_next_page():
                ekinet_driver.go_next_page()
            else:
                break

    except Exception as e:
        print(f"{CmdDecorator.RED}{CmdDecorator.BOLD}error: {e}{CmdDecorator.END}")

    finally:
        driver.close()



if __name__ == "__main__":
    main()



