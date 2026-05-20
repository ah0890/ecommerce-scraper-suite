"""
CSS Selectors Configuration for Amazon.com
Update these if Amazon changes their HTML structure
"""
from typing import List

class AmazonSelectors:
    """Centralized selector configuration (simple class, not dataclass)"""
    
    # Product container
    CONTAINER: str = "div[data-component-type='s-search-result']"
    
    # Title selectors (in priority order) - ✅ Plain class attribute
    TITLE: List[str] = [
        "[data-cy='title-recipe']",      # Current Amazon structure (2026)
        "h2 a span",                      # Legacy structure
        "h2 a",                           # Fallback
        "h2",                             # Broadest fallback
    ]
    
    # Price selectors
    PRICE: str = "span.a-price > span.a-offscreen"
    
    # Additional fields (optional)
    RATING: str = ".a-icon-star-small .a-icon-alt"
    REVIEWS: str = "span[aria-label*='ratings']"
    ASIN_ATTR: str = "data-asin"
    URL_SELECTOR: str = "h2 a"
    
    # CAPTCHA indicators
    CAPTCHA_KEYWORDS: List[str] = [
        "captcha", "type the characters", "enter the characters"
    ]
    
    @classmethod
    def get(cls, field_name: str):
        """Get selector by field name"""
        return getattr(cls, field_name.upper(), None)