from src.core.base_scraper import BaseScraper
from src.core.extractor import ProductData
from selenium.webdriver.common.by import By

class AmazonScraper(BaseScraper):
    CONTAINER_SELECTOR = "div[data-component-type='s-search-result']"
    TITLE_SELECTORS = ["[data-cy='title-recipe']", "h2 a span", "h2 a", "h2"]
    PRICE_SELECTOR = "span.a-price > span.a-offscreen"
    ASIN_ATTR = "data-asin"

    def get_search_url(self, page: int) -> str:
        return f"https://www.amazon.com/s?k={self.keyword.replace(' ', '+')}&page={page}"

    def get_containers(self):
        return self.driver.find_elements(By.CSS_SELECTOR, self.CONTAINER_SELECTOR)

    def extract_item_data(self, item):
        title = self.extractor.extract_title(item, self.TITLE_SELECTORS)
        price = self.extractor.extract_price(item, self.PRICE_SELECTOR)
        asin = item.get_attribute(self.ASIN_ATTR)
        return self.extractor.validate_and_create(title, price, self.keyword, asin=asin) if title and price else None