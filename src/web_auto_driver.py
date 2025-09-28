from webdriver_manager.microsoft import EdgeChromiumDriverManager
from msedge.selenium_tools import Edge,EdgeOptions
import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from copy import deepcopy
from typing import Callable
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.service import Service

from .cmd_decorator import CmdDecorator

class WebAutoDriver:


    def __init__(self, profile_path, profile_name, is_headless=False, wait_time=1):

        ##バックグラウンドで実行する際のオプション
        ##コメント外すとバックグラウンドで実行される
        options=EdgeOptions()
        options.use_chromium=True #これを設定しないとアカウントを保持できない
        if is_headless:
            options.add_argument("--headless=new") #selenium4.8以降のheadlessはこうやる
        # options.add_argument('--no-sandbox')
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument(f"--profile-directory={profile_name}")
        # options.add_argument("--ignore-certificate-errors")
        ##


        # なんかinstallもとのurlの名前解決出ないエラーがでてる(2025/7/26現在)
        # driver_manager=EdgeChromiumDriverManager().install()

        # ↓これだととりあえず動く (https://x.com/tech_wiki/status/1946459450514301014)
        driver_manager = EdgeChromiumDriverManager(
            url="https://msedgedriver.microsoft.com",
            latest_release_url="https://msedgedriver.microsoft.com/LATEST_RELEASE",
        ).install()

        driver=Edge(
            driver_manager,
            options=options,
        )

        driver.maximize_window()
        driver.implicitly_wait(5)
        time.sleep(random.uniform(2.5,3.5))
    
        self.driver = driver # ドライバーを保持
        self.wait_time = wait_time


    @property
    def current_url(self):
        return self.driver.current_url


    def access_url(self, url):
        self.driver.get(url)
        time.sleep(self.wait_time)

    
    def close(self):
        self.driver.close()
        self.driver.quit()


    def get_elements_by_text(self, text):
        """
        テキストが一致する要素を全部取得する
        """
        elements = self.driver.find_elements(By.XPATH, f"//*[text()='{text}']")

        def debug_elemets():
            print(f"{CmdDecorator.BOLD}{CmdDecorator.GREEN}get_element_by_text:{CmdDecorator.END}")
            for i, element in enumerate(elements):
                print(f"{i}: {element.text}")
            print("\n")

        debug_elemets()

        return elements
    

    def get_element_by_id(self, id:str):
        return self.driver.find_element(By.ID, id)
    

    def get_element_by_name(self, name:str):
        return self.driver.find_element(By.NAME, name)



    def click_element(self, element:WebElement, wait_time=1.5):
        time.sleep(wait_time)
        element.click()


    def clear_input_text(self, input_element:WebElement, wait_time=1):
        time.sleep(wait_time)
        input_element.clear()

    def input_text(self, input_element:WebElement, input_text="", wait_time=1):
        """
        element: この中に入力用のtagが存在する
        """
        time.sleep(wait_time)
        input_element.send_keys(input_text) #まだpostはされない


    def get_select_option_value(self, select_element:WebElement, option_text:str):
        """
        selectボックスのoptionに設定されたvalueを取得する
        """
        options = select_element.find_elements(By.TAG_NAME, "option")

        value = ""
        option:WebElement
        for option in options:
            if option.text == option_text:
                value = option.get_attribute("value")
                break
        return value
    

    def select_option(self, select_element:WebElement, option_text:str):
        value = self.get_select_option_value(select_element, option_text)
        select = Select(select_element)
        select.select_by_value(value)


    def get_elements_by_class(self, class_name:str):

        if " " in class_name:
            class_name = "." + class_name.replace(" ", ".")
            elements = self.driver.find_elements(By.CSS_SELECTOR, class_name)
        else:
            elements = self.driver.find_elements(By.CLASS_NAME, class_name)

        return elements


    def move_to_element(self, element:WebElement, wait_time=1):
        time.sleep(wait_time)
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)


    def back(self, wait_time=1.5):
        time.sleep(wait_time)
        self.driver.back()