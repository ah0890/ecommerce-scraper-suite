"""
Data extraction and validation logic
Pydantic V2 compatible with field_validator
"""
from typing import Optional, Dict, List
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from pydantic import BaseModel, field_validator, Field
from datetime import datetime
import re


class ProductData(BaseModel):
    """
    Validated product data model using Pydantic V2
    Ensures data quality before export
    """
    title: str = Field(..., min_length=1, description="Product title")
    price: str = Field(..., min_length=1, description="Product price as shown on Amazon")
    rating: Optional[float] = Field(default=None, description="Product rating (1-5)")
    reviews_count: Optional[int] = Field(default=None, description="Number of reviews")
    asin: Optional[str] = Field(default=None, description="Amazon Standard Identification Number")
    url: Optional[str] = Field(default=None, description="Product page URL")
    keyword: str = Field(..., description="Search keyword used for scraping")
    scraped_at: str = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="ISO timestamp when data was scraped"
    )
    
    @field_validator('price')
    @classmethod
    def validate_price_format(cls, v: str) -> str:
        """Ensure price contains numeric value and is not placeholder text"""
        if not v or v.lower() in ['see price', 'n/a', '$', 'pkr', '₹', '']:
            raise ValueError("Invalid price value")
        # Extract numeric part for validation (allows $, PKR, commas, decimals)
        numeric = re.sub(r'[^\d.,]', '', v)
        if not numeric:
            raise ValueError("Price must contain numeric value")
        return v.strip()
    
    @field_validator('title')
    @classmethod
    def clean_title(cls, v: str) -> str:
        """Clean common artifacts from title like 'Sponsored' prefixes"""
        if not v:
            return v
        # Remove Sponsored markers and clean whitespace
        cleaned = v.replace('Sponsored\n', '').replace('Sponsored', '').strip()
        # Remove extra newlines/spaces
        cleaned = ' '.join(cleaned.split())
        return cleaned
    
    @field_validator('rating')
    @classmethod
    def validate_rating_range(cls, v: Optional[float]) -> Optional[float]:
        """Ensure rating is between 0 and 5 if present"""
        if v is not None and not (0 <= v <= 5):
            raise ValueError("Rating must be between 0 and 5")
        return v
    
    def to_ai_format(self) -> Dict[str, str]:
        """
        Convert to AI training format (input/output pairs)
        Used for fine-tuning language models
        """
        return {
            "input": f"Product Title: {self.title}",
            "output": f"The estimated price on Amazon is {self.price}.",
            "metadata": {
                "asin": self.asin,
                "rating": self.rating,
                "reviews_count": self.reviews_count,
                "scraped_at": self.scraped_at,
                "keyword": self.keyword
            }
        }
    
    def to_dict(self) -> Dict:
        """Convert to plain dictionary for JSON/CSV export"""
        return self.model_dump()


class DataExtractor:
    """
    Handles data extraction from Selenium WebElement objects
    Uses fallback selectors and robust error handling
    """
    
    @staticmethod
    def extract_title(item: WebElement, selectors: List[str]) -> Optional[str]:
        """
        Extract title using fallback selector chain
        
        Args:
            item: Selenium WebElement (product container)
            selectors: List of CSS selectors to try in order
            
        Returns:
            Cleaned title string or None if not found
        """
        for selector in selectors:
            try:
                elements = item.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    # Try .text first, fallback to textContent for JS-rendered content
                    text = elements[0].text.strip()
                    if not text:
                        text = elements[0].get_attribute('textContent')
                        text = text.strip() if text else ""
                    
                    # Validate: non-empty and not just "Sponsored"
                    if text and text.lower() not in ['sponsored', '']:
                        return text
            except Exception:
                # Silently continue to next selector
                continue
        return None
    
    @staticmethod
    def extract_price(item: WebElement, selector: str) -> Optional[str]:
        """
        Extract price using reliable textContent method
        
        Args:
            item: Selenium WebElement (product container)
            selector: CSS selector for price element
            
        Returns:
            Price string or None if not found
        """
        try:
            elements = item.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                # Use textContent to catch JS-rendered prices
                price = elements[0].get_attribute('textContent')
                if price:
                    price = price.strip()
                # Validate: non-empty and not placeholder
                if price and price not in ['', '$', 'PKR', '₹', 'See price']:
                    return price
        except Exception:
            pass
        return None
    
    @staticmethod
    def extract_rating(item: WebElement, selector: str) -> Optional[float]:
        """
        Extract numeric rating from star element
        
        Args:
            item: Selenium WebElement (product container)
            selector: CSS selector for rating element
            
        Returns:
            Float rating (e.g., 4.5) or None
        """
        try:
            elements = item.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                text = elements[0].get_attribute('textContent') or elements[0].text
                # Extract number from text like "4.5 out of 5 stars"
                match = re.search(r'(\d+\.?\d*)', text)
                if match:
                    rating = float(match.group(1))
                    if 0 <= rating <= 5:  # Valid rating range
                        return rating
        except Exception:
            pass
        return None
    
    @staticmethod
    def extract_reviews_count(item: WebElement, selector: str) -> Optional[int]:
        """
        Extract number of reviews from text
        
        Args:
            item: Selenium WebElement (product container)
            selector: CSS selector for reviews element
            
        Returns:
            Integer count or None
        """
        try:
            elements = item.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                text = elements[0].get_attribute('textContent') or elements[0].text
                # Extract number from text like "1,234 ratings"
                match = re.search(r'([\d,]+)', text)
                if match:
                    # Remove commas and convert to int
                    count_str = match.group(1).replace(',', '')
                    return int(count_str)
        except Exception:
            pass
        return None
    
    @staticmethod
    def extract_asin(item: WebElement, attr_name: str) -> Optional[str]:
        """
        Extract ASIN from data attribute
        
        Args:
            item: Selenium WebElement (product container)
            attr_name: HTML attribute name (e.g., "data-asin")
            
        Returns:
            ASIN string or None
        """
        try:
            return item.get_attribute(attr_name)
        except Exception:
            return None
    
    @staticmethod
    def extract_url(item: WebElement, selector: str) -> Optional[str]:
        """
        Extract product page URL from link element
        
        Args:
            item: Selenium WebElement (product container)
            selector: CSS selector for the link
            
        Returns:
            Full URL or None
        """
        try:
            elements = item.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                href = elements[0].get_attribute('href')
                if href and href.startswith('http'):
                    return href
        except Exception:
            pass
        return None
    
    @staticmethod
    def validate_and_create(
        title: Optional[str],
        price: Optional[str],
        keyword: str,
        asin: Optional[str] = None,
        rating: Optional[float] = None,
        reviews_count: Optional[int] = None,
        url: Optional[str] = None
    ) -> Optional[ProductData]:
        """
        Create validated ProductData instance
        
        Args:
            title: Product title (required)
            price: Product price (required)
            keyword: Search keyword used (required)
            asin: Optional ASIN
            rating: Optional rating
            reviews_count: Optional review count
            url: Optional product URL
            
        Returns:
            ProductData instance or None if validation fails
        """
        # Required fields check
        if not title or not price:
            return None
        
        try:
            return ProductData(
                title=title,
                price=price,
                keyword=keyword,
                asin=asin,
                rating=rating,
                reviews_count=reviews_count,
                url=url
            )
        except Exception as e:
            # Log validation error but don't crash the scraper
            from src.utils.logger import logger
            logger.debug(f"⚠️ ProductData validation failed: {e} | title='{title}', price='{price}'")
            return None
    
    @staticmethod
    def extract_all(item: WebElement, selectors: dict, keyword: str) -> Optional[ProductData]:
        """
        Extract all fields from a product container in one call
        
        Args:
            item: Selenium WebElement (product container)
            selectors: Dict of field names to selector lists/strings
            keyword: Search keyword for context
            
        Returns:
            Validated ProductData or None
        """
        try:
            # Extract each field using appropriate method
            title = DataExtractor.extract_title(item, selectors.get('TITLE', []))
            price = DataExtractor.extract_price(item, selectors.get('PRICE', ''))
            
            # Skip if required fields missing
            if not title or not price:
                return None
            
            # Extract optional fields
            asin = DataExtractor.extract_asin(item, selectors.get('ASIN_ATTR', 'data-asin'))
            rating = DataExtractor.extract_rating(item, selectors.get('RATING', ''))
            reviews = DataExtractor.extract_reviews_count(item, selectors.get('REVIEWS', ''))
            url = DataExtractor.extract_url(item, selectors.get('URL_SELECTOR', ''))
            
            # Create and return validated object
            return DataExtractor.validate_and_create(
                title=title,
                price=price,
                keyword=keyword,
                asin=asin,
                rating=rating,
                reviews_count=reviews,
                url=url
            )
        except Exception as e:
            from src.utils.logger import logger
            logger.debug(f"⚠️ extract_all error: {e}")
            return None