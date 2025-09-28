from pathlib import Path
ROOT_DIR = Path(__file__).parent.parent
import sys
sys.path.append(str(ROOT_DIR))

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from src.element_filter import ElementFilter
from src.web_auto_driver import WebAutoDriver
from env import *
import time
import re


def convert_japanese_date_to_yyyymmdd(date_str):
    # 正規表現で年月日を抽出
    match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', date_str)
    if not match:
        raise ValueError("日付の形式が正しくありません")
    year, month, day = match.groups()
    # 0埋めして連結
    return f"{int(year):04d}{int(month):02d}{int(day):02d}"

def main():


    driver = WebAutoDriver(PROFILE_PATH, PROFILE_NAME)

    url="https://www.eki-net.com/Personal/Top/Index"
    driver.access_url(url)

    # ログインボタンをクリック
    text = "ログイン"
    elements = driver.get_elements_by_text(text)
    element = elements[1]
    driver.click_element(element)


    # ログイン
    id = "TxtUserID"
    element = driver.get_element_by_id(id)
    driver.click_element(element)
    driver.clear_input_text(element)
    driver.input_text(element, EKINET_USER_ID)

    id = "TxtPassword"
    element = driver.get_element_by_id(id)
    driver.click_element(element)
    driver.clear_input_text(element)
    driver.input_text(element, EKINET_PASSWORD)


    id = "BtnEkinetLogin"
    element = driver.get_element_by_id(id)
    driver.click_element(element)


    # マイページに移動
    id = "linkBtnAfterMyPage"
    element = driver.get_element_by_id(id)
    driver.click_element(element)

    name = "PautButton"
    element = driver.get_element_by_name(name)
    driver.click_element(element)


    # 履歴の取得
    name = "UsedDateFrom"
    option_text = "2025年3月"
    element = driver.get_element_by_name(name)
    driver.select_option(element, option_text)

    name = "UsedDateTo"
    option_text = "2025年6月"
    element = driver.get_element_by_name(name)
    driver.select_option(element, option_text)


    ## 履歴のリストを取得
    class_name="myTop_ticketW tmp_spmT0"
    elements = driver.get_elements_by_class(class_name)
    element:WebElement
    for element in elements:

        class_name_date="compSeat_formTrainSubGeton-date"
        elements_date = element.find_elements(By.CLASS_NAME, class_name_date)
        date = elements_date[0].text
        print(date)
        date_str = convert_japanese_date_to_yyyymmdd(date)
        print(date_str)

        anchor_elements = element.find_elements(By.TAG_NAME, "a")
        next_anchor_element:WebElement = ElementFilter.filter_by_text(anchor_elements, "領収書")[0] #領収書のelementを取得

        driver.move_to_element(next_anchor_element)
        next_anchor_element.click()

        download_button_id="BtnReceiptIssued"
        download_button_element = driver.get_element_by_id(download_button_id)
        driver.click_element(download_button_element)

        

        time.sleep(5)

        driver.back()
            


    time.sleep(5)

    driver.close()


if __name__ == "__main__":
    main()
