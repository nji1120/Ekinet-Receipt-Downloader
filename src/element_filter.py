from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By

class ElementFilter:

    @classmethod
    def filter_by_class(cls, elements:list[WebElement], class_name:str):
        filtered_elements = []
        element:WebElement
        for element in elements:
            if element.find_element(By.CLASS_NAME, class_name) is not None:
                filtered_elements.append(element)

        return filtered_elements
    

    @classmethod
    def filter_by_tag(cls, elements:list[WebElement], tag:str):
        filtered_elements = []
        element:WebElement
        for element in elements:
            if element.find_element(By.TAG_NAME, tag) is not None:
                filtered_elements.append(element)

        return filtered_elements
    

    @classmethod
    def filter_by_text(cls, elements:list[WebElement], text:str):
        filtered_elements = []
        element:WebElement
        for element in elements:
            if text in element.text:
                filtered_elements.append(element)

        return filtered_elements
    

    @classmethod
    def filter_by_activate(cls, elements:list[WebElement]):
        """
        disabledが無い要素のみを抽出
        """
        filtered_elements = []
        element:WebElement
        for element in elements:
            if element.get_attribute("disabled") is None:
                filtered_elements.append(element)

        return filtered_elements
