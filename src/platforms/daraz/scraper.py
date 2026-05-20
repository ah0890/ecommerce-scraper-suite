from src.core.base_scraper import BaseScraper
from selenium.webdriver.common.by import By

class DarazScraper(BaseScraper):
    CONTAINER_SELECTOR = "div.c2prKC"
    TITLE_SELECTOR = "div.c16H9d"
    PRICE_SELECTOR = "span.c13VH6"

    def get_search_url(self, page: int) -> str:
        return f"https://www.daraz.pk/catalog/?q={self.keyword.replace(' ', '+')}&page={page}"

    def get_containers(self):
        return self.driver.find_elements(By.CSS_SELECTOR, self.CONTAINER_SELECTOR)

    def extract_item_data(self, item):
        try:
            title = item.find_element(By.CSS_SELECTOR, self.TITLE_SELECTOR).text.strip()
            price = item.find_element(By.CSS_SELECTOR, self.PRICE_SELECTOR).text.strip()
            return self.extractor.validate_and_create(title, price, self.keyword) if title and price else None
        except: return None