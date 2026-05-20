from src.core.base_scraper import BaseScraper
from selenium.webdriver.common.by import By

class eBayScraper(BaseScraper):
    CONTAINER_SELECTOR = "li.s-item"
    TITLE_SELECTOR = "h3.s-item__title"
    PRICE_SELECTOR = "span.s-item__price"

    def get_search_url(self, page: int) -> str:
        return f"https://www.ebay.com/sch/i.html?_nkw={self.keyword.replace(' ', '+')}&_pgn={page}"

    def get_containers(self):
        return self.driver.find_elements(By.CSS_SELECTOR, self.CONTAINER_SELECTOR)

    def extract_item_data(self, item):
        try:
            title = item.find_element(By.CSS_SELECTOR, self.TITLE_SELECTOR).text.strip().replace("NEW LISTING", "").strip()
            price = item.find_element(By.CSS_SELECTOR, self.PRICE_SELECTOR).text.strip()
            return self.extractor.validate_and_create(title, price, self.keyword) if title and price else None
        except: return None