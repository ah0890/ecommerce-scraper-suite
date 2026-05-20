import time
import random
from typing import List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import undetected_chromedriver as uc
from src.core.selectors import AmazonSelectors
from src.core.extractor import DataExtractor, ProductData
from src.utils.logger import logger

class AmazonScraper:
    def __init__(self, keyword: str, target_items: int = 100, headless: bool = False, max_pages: int = 10, min_delay: float = 3, max_delay: float = 7):
        self.keyword, self.target_items, self.headless = keyword, target_items, headless
        self.max_pages, self.min_delay, self.max_delay = max_pages, min_delay, max_delay
        self.selectors, self.extractor, self.driver, self.results = AmazonSelectors(), DataExtractor(), None, []
    
    def _init_driver(self):
        opts = uc.ChromeOptions()
        if self.headless:
            opts.add_argument("--headless=new")
            opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--disable-gpu"); opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage"); opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        opts.page_load_strategy = 'eager'
        logger.info("🔧 Launching Chrome...")
        self.driver = uc.Chrome(options=opts, use_subprocess=True)
        self.driver.set_page_load_timeout(30)
    
    def _human_delay(self): time.sleep(random.uniform(self.min_delay, self.max_delay))
    def _check_captcha(self): return any(k in self.driver.page_source.lower() for k in self.selectors.CAPTCHA_KEYWORDS)
    
    def _handle_captcha(self):
        logger.warning("🛑 CAPTCHA detected! Solve in browser...")
        for i in range(45, 0, -1): print(f"⏰ {i}s...", end='\r'); time.sleep(1)
        print()
        self.driver.refresh(); self._human_delay()
    
    def _scrape_page(self, page_num: int) -> List[ProductData]:
        url = f"https://www.amazon.com/s?k={self.keyword.replace(' ', '+')}&page={page_num}"
        try: self.driver.get(url)
        except TimeoutException: return []
        self._human_delay()
        if self._check_captcha(): self._handle_captcha()
        try: WebDriverWait(self.driver, 12).until(EC.presence_of_element_located((By.CSS_SELECTOR, self.selectors.CONTAINER)))
        except TimeoutException: return []
        
        containers = self.driver.find_elements(By.CSS_SELECTOR, self.selectors.CONTAINER)
        logger.info(f"🔍 Found {len(containers)} containers")
        products = []
        for item in containers:
            try:
                t = self.extractor.extract_title(item, self.selectors.TITLE)
                p = self.extractor.extract_price(item, self.selectors.PRICE)
                a = item.get_attribute(self.selectors.ASIN_ATTR)
                prod = self.extractor.validate_and_create(t, p, self.keyword, a)
                if prod: products.append(prod); logger.info(f"✅ [{len(self.results)+len(products)}] {t[:40]}... | {p}")
            except: continue
        return products
    
    def run(self) -> List[ProductData]:
        logger.info(f"🚀 Starting scrape for '{self.keyword}' (target: {self.target_items})")
        self._init_driver(); self.results = []; page = 1; empty = 0
        try:
            while len(self.results) < self.target_items:
                pp = self._scrape_page(page); self.results.extend(pp)
                if not pp: empty += 1
                else: empty = 0
                if empty >= 3 or page >= self.max_pages or len(self.results) >= self.target_items: break
                page += 1; self._human_delay()
        except KeyboardInterrupt: pass
        finally: self.close()
        return self.results
    
    def close(self):
        if self.driver:
            try: self.driver.quit()
            except: pass
    
    def get_ai_formatted(self): return [p.to_ai_format() for p in self.results]
