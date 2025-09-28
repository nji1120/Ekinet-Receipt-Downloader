from .web_auto_driver import WebAutoDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from .element_filter import ElementFilter
from pathlib import Path
import re
import os
import time
import shutil

class EkinetDriver:

    def __init__(self, web_driver:WebAutoDriver, index_url:str):

        self.web_driver:WebAutoDriver = web_driver
        self.index_url = index_url


    def login(self, user_id:str, password:str):

        # ホームページにアクセス
        self.web_driver.access_url(self.index_url)

        # ログイン画面へ
        login_button_text="ログイン"
        login_button_element = self.web_driver.get_elements_by_text(login_button_text)[1]
        self.web_driver.click_element(login_button_element)


        # ログイン
        user_id_id="TxtUserID"
        self.__input_text(user_id_id, user_id)

        password_id="TxtPassword"
        self.__input_text(password_id, password)

        login_button_id="BtnEkinetLogin"
        self.__click_element_by_id(login_button_id)


    def is_security_auth(self):
        current_url:str = str(self.web_driver.current_url)
        if "SecurityAdditional".upper() in current_url.upper():
            return True
        else:
            return False



    def move_to_history_page(self):
        my_page_button_id="linkBtnAfterMyPage"
        self.__click_element_by_id(my_page_button_id)

        history_button_name="PastButton"
        history_button_element = self.web_driver.get_element_by_name(history_button_name)
        self.web_driver.move_to_element(history_button_element)
        self.web_driver.click_element(history_button_element)


    def set_history_date_term(self, from_date:str, to_date:str):
        """
        from_date: ex) 2025年3月
        to_date: ex) 2025年6月
        """
        from_date_name="UsedDateFrom"
        self.__select_option(from_date_name, from_date)

        to_date_name="UsedDateTo"
        self.__select_option(to_date_name, to_date)

        # 絞り込みボタンをクリック
        class_name="reserveList_refineBtnW"
        elements = self.web_driver.get_elements_by_class(class_name)
        confirm_date_button_element = ElementFilter.filter_by_text(elements, "絞り込む")[0]
        self.web_driver.move_to_element(confirm_date_button_element)
        self.web_driver.click_element(confirm_date_button_element)


    def get_history_list(self):
        history_list_class_name="myTop_ticketW tmp_spmT0"
        history_list_elements = self.web_driver.get_elements_by_class(history_list_class_name)

        return history_list_elements
    
    def is_refund(self, history_element:WebElement):
        """
        払い戻しの場合はtrueを返す
        """
        result=False
        if "払戻済" in history_element.text:
            result=True
        return result

    def get_history_date(self, history_element:WebElement):
        class_name_date="compSeat_formTrainSubGeton-date"
        elements_date = history_element.find_elements(By.CLASS_NAME, class_name_date)
        date = elements_date[0].text
        date_str = self.__convert_japanese_date_to_yyyymmdd(date)
        return date_str
    

    def get_history_id(self, history_element:WebElement):
        class_name_id="compSeat_formTrainSubGeton-reserveNum"
        elements_id = history_element.find_elements(By.CLASS_NAME, class_name_id)
        element_id:WebElement = ElementFilter.filter_by_text(elements_id, "予約番号")[0]

        history_id = str(element_id.text).replace("予約番号：", "")
        return history_id
    

    def get_from_to_station_name(self, history_element:WebElement):
        """
        return from_station_name, to_station_name
        """

        from_station_name = self.__get_station_name(history_element, True)
        to_station_name = self.__get_station_name(history_element, False)

        return from_station_name, to_station_name



    def download_receipt(self, history_element:WebElement):
        """
        history_element: 履歴のelement
        終わった後にback()を呼ぶこと
        """
        anchor_elements = history_element.find_elements(By.TAG_NAME, "a")
        next_anchor_element:WebElement = ElementFilter.filter_by_text(anchor_elements, "領収書")[0] #領収書のelementを取得
        self.web_driver.move_to_element(next_anchor_element)

        # 領収書取得ページへ移動
        self.web_driver.click_element(next_anchor_element)

        # 領収書取得ボタンをクリック (自動ダウンロードされる)
        download_button_id="BtnReceiptIssued"
        download_button_element = self.web_driver.get_element_by_id(download_button_id)
        self.web_driver.move_to_element(download_button_element)
        self.web_driver.click_element(download_button_element)
        time.sleep(3)
        

    def get_latest_download_file_path(self, download_dir:Path):
        """
        download_dir: ダウンロードディレクトリのパス
        """
        download_dir = Path(download_dir)
        download_files = download_dir.glob("*.pdf")
        latest_download_file = max(download_files, key=os.path.getctime)
        return Path(latest_download_file)

    def rename_receipt(self, download_file_path:Path, new_file_path:Path, new_file_name:str):
        """
        download_file_path: ダウンロードしたファイルのパス
        new_file_name: 新しいファイル名
        """
        new_file_path = new_file_path / new_file_name
        shutil.move(download_file_path, new_file_path)


    def is_next_page(self):
        next_page_elements = self.__get_next_page_elements()
        return len(next_page_elements) > 0
    

    def go_next_page(self):
        next_page_elements = self.__get_next_page_elements()
        next_page_element = next_page_elements[0]
        self.web_driver.click_element(next_page_element)


    # =================================== private functions =================================== #
    def __input_text(self, element_id:str, input_text:str):
        element = self.web_driver.get_element_by_id(element_id)
        self.web_driver.click_element(element)
        self.web_driver.clear_input_text(element)
        self.web_driver.input_text(element, input_text)


    def __click_element_by_id(self, element_id:str):
        element = self.web_driver.get_element_by_id(element_id)
        self.web_driver.click_element(element)


    def __select_option(self, element_name:str, option_text:str):
        element = self.web_driver.get_element_by_name(element_name)
        self.web_driver.select_option(element, option_text)

    def __convert_japanese_date_to_yyyymmdd(self,date_str):
        # 正規表現で年月日を抽出
        match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', date_str)
        if not match:
            raise ValueError("日付の形式が正しくありません")
        year, month, day = match.groups()
        # 0埋めして連結
        return f"{int(year):04d}{int(month):02d}{int(day):02d}"

    def __get_next_page_elements(self):
        class_name="ts_resultTicketNextprevItemPrevbtn form_transfertousedtab"
        next_page_candidates = self.web_driver.get_elements_by_class(class_name)
        next_page_elements = ElementFilter.filter_by_text(next_page_candidates, "次のページ")
        next_page_elements = ElementFilter.filter_by_activate(next_page_elements)
        return next_page_elements
    
    def __get_station_name(self, history_element:WebElement, is_from:bool):

        if is_from:
            class_name_from_to_station="compSeat_formTrainSubReslutStNameGeton"
        else:
            class_name_from_to_station="compSeat_formTrainSubReslutStNameGetoff"

        element_from_to_station:WebElement = history_element.find_elements(By.CLASS_NAME, class_name_from_to_station)[0]
        element_dt:WebElement = element_from_to_station.find_elements(By.TAG_NAME, "dt")[0]
        return element_dt.text

