"""
Abstract base class for all platform scrapers
"""
from abc import ABC, abstractmethod
from typing import List
import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from src.core.extractor import ProductData, DataExtractor
from src.utils.logger import logger


class BaseScraper(ABC):
    """Base class handling driver setup, pagination, and safety logic."""
    
    def __init__(self, keyword: str, target_items: int = 100, headless: bool = False, max_pages: int = 10):
        self.keyword = keyword
        self.target_items = target_items
        self.headless = headless
        self.max_pages = max_pages
        self.driver = None
        self.results: List[ProductData] = []
        self.extractor = DataExtractor()

    def _init_driver(self):
        opts = uc.ChromeOptions()
        if self.headless:
            opts.add_argument("--headless=new")
            opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        opts.page_load_strategy = 'eager'
        logger.info("🔧 Launching Chrome...")
        self.driver = uc.Chrome(options=opts, use_subprocess=True)
        self.driver.set_page_load_timeout(30)

    def _human_delay(self):
        time.sleep(random.uniform(3, 6))

    def _check_captcha(self) -> bool:
        source = self.driver.page_source.lower()
        return any(kw in source for kw in ["captcha", "type the characters", "robot verification"])

    def _handle_captcha(self):
        logger.warning("🛑 CAPTCHA detected! Solve in browser...")
        for i in range(45, 0, -1):
            print(f" {i}s...", end='\r')
            time.sleep(1)
        print()
        self.driver.refresh()
        self._human_delay()

    @abstractmethod
    def get_search_url(self, page: int) -> str:
        pass

    @abstractmethod
    def get_containers(self):
        pass

    @abstractmethod
    def extract_item_data(self, item):
        pass

    def run(self) -> List[ProductData]:
        logger.info(f"🚀 Starting {self.__class__.__name__} for '{self.keyword}' (target: {self.target_items})")
        self._init_driver()
        self.results = []
        page = 1
        empty_pages = 0

        try:
            while len(self.results) < self.target_items:
                url = self.get_search_url(page)
                logger.info(f"📄 Page {page} | URL: {url}")
                try:
                    self.driver.get(url)
                except TimeoutException:
                    logger.warning("⚠️ Timeout, skipping page...")
                    page += 1
                    continue

                self._human_delay()
                if self._check_captcha():
                    self._handle_captcha()

                try:
                    WebDriverWait(self.driver, 12).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, self.CONTAINER_SELECTOR))
                    )
                except TimeoutException:
                    logger.warning("⚠️ Containers didn't load, skipping page...")
                    page += 1
                    continue

                containers = self.get_containers()
                logger.info(f"🔍 Found {len(containers)} containers")

                if not containers:
                    empty_pages += 1
                    if empty_pages >= 3:
                        logger.info("⛔ 3 empty pages, stopping...")
                        break
                else:
                    empty_pages = 0

                for item in containers:
                    data = self.extract_item_data(item)
                    if data:
                        self.results.append(data)
                        logger.info(f"✅ [{len(self.results)}] {data.title[:40]}... | {data.price}")
                        if len(self.results) >= self.target_items:
                            break

                if len(self.results) >= self.target_items or page >= self.max_pages:
                    break
                page += 1
                self._human_delay()

        except KeyboardInterrupt:
            logger.warning("️ Interrupted by user")
        finally:
            self.close()
        return self.results

    def close(self):
        logger.info("🏁 Closing browser...")
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass