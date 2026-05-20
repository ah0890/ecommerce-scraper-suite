from src.core.base_scraper import BaseScraper
from selenium.webdriver.common.by import By

class AliExpressScraper(BaseScraper):
    CONTAINER_SELECTOR = "div.manhattan--itemList--item--"
    TITLE_SELECTOR = "a.manhattan--itemList--title--"
    PRICE_SELECTOR = "span.manhattan--itemList--price--value--"

    def get_search_url(self, page: int) -> str:
        kw = self.keyword.replace(' ', '-')
        return f"https://www.aliexpress.com/w/wholesale-{kw}.html?page={page}"

    def get_containers(self):
        return self.driver.find_elements(By.CSS_SELECTOR, self.CONTAINER_SELECTOR)

    def extract_item_data(self, item):
        try:
            title = item.find_element(By.CSS_SELECTOR, self.TITLE_SELECTOR).text.strip()
            price = item.find_element(By.CSS_SELECTOR, self.PRICE_SELECTOR).text.strip()
            return self.extractor.validate_and_create(title, price, self.keyword) if title and price else None
        except: return None