import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.core.scraper import AmazonScraper
from src.storage.exporter import DataExporter
from src.utils.logger import logger
from dotenv import load_dotenv
load_dotenv()

def parse_args():
    p = argparse.ArgumentParser(description="🤖 Amazon AI Dataset Scraper")
    p.add_argument('-k', '--keyword', required=True); p.add_argument('-n', '--items', type=int, default=100)
    p.add_argument('-p', '--pages', type=int, default=10); p.add_argument('--headless', action='store_true')
    p.add_argument('-f', '--formats', default='json'); p.add_argument('--ai-format', action='store_true')
    p.add_argument('--no-ai', action='store_true')
    return p.parse_args()

def main():
    args = parse_args()
    ai = args.ai_format or not args.no_ai
    scraper = AmazonScraper(keyword=args.keyword, target_items=args.items, headless=args.headless, max_pages=args.pages)
    res = scraper.run()
    if res:
        fmts = [x.strip() for x in args.formats.split(',')]
        safe = args.keyword.replace(' ', '_').replace('/', '_')
        exported = DataExporter.export_multiple(res, f"amazon_{safe}", fmts, ai)
        logger.info(f"🎉 Success! {len(res)} items -> {', '.join(exported)}")
    else: logger.error("❌ No data extracted.")
    os._exit(0)

if __name__ == "__main__":
    try: main()
    except Exception as e: logger.exception(f"💥 {e}"); os._exit(1)
