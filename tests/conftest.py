import pytest, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def sample_product_data():
    return {"title": "Test Laptop", "price": "$999.99", "keyword": "laptop"}
