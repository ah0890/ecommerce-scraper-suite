# 🛒 Ecommerce Scraper Suite

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Selenium](https://img.shields.io/badge/Selenium-4.x-43B02A?logo=selenium&logoColor=white)](https://selenium.dev)
[![Pydantic](https://img.shields.io/badge/Pydantic-V2-E92063?logo=pydantic&logoColor=white)](https://pydantic.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-pytest-2A9D8F)](https://pytest.org)

> Professional, multi-platform ecommerce data extraction engine. Currently optimized for **Amazon**, with modular architecture designed to seamlessly integrate **eBay, Daraz, AliExpress**, and more. Features anti-detection, Pydantic V2 validation, AI-ready dataset export, and production-grade testing.

## ✨ Features
- ✅ **Amazon Integration**: Extract titles, prices, ASINs, ratings & reviews from search results
- 🧩 **Modular Platform Design**: Add new marketplaces in `<30 mins` via `src/platforms/`
- 🤖 **Anti-Detection & Stealth**: `undetected-chromedriver`, human-like delays, CAPTCHA handling
- 📊 **AI-Ready Export**: Clean `input/output` JSON pairs for LLM fine-tuning & price prediction models
- 🛡️ **Pydantic V2 Validation**: Strict data typing, cleaning, and error handling
- 📁 **Multi-Format Output**: JSON, CSV, with optional raw/AI training formats
- 🧪 **Test Coverage**: `pytest` suite for selectors, data models, and extraction logic
- 📝 **Structured Logging**: Timestamped console + file logs for debugging & monitoring

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Chrome browser installed
- Git

### Installation
```bash
git clone https://github.com/ah0890/ecommerce-scraper-suite.git
cd ecommerce-scraper-suite
python -m venv .venv
.venv\Scripts\activate  # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt