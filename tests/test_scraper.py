import pytest
from src.core.selectors import AmazonSelectors
from src.core.extractor import ProductData

class TestSelectors:
    def test_container(self): assert "data-component-type" in AmazonSelectors.CONTAINER
    def test_title(self): assert isinstance(AmazonSelectors.TITLE, list) and len(AmazonSelectors.TITLE) > 0

class TestProductData:
    def test_valid(self):
        p = ProductData(title="Test", price="$10.00", keyword="t")
        assert p.title == "Test"
    def test_clean(self):
        p = ProductData(title="Sponsored\nItem", price="$5", keyword="t")
        assert "Sponsored" not in p.title
    def test_ai_format(self):
        p = ProductData(title="Mouse", price="$20", keyword="m")
        ai = p.to_ai_format()
        assert "Mouse" in ai["input"] and "$20" in ai["output"]
