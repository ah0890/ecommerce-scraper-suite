import json
import csv
from pathlib import Path
import pandas as pd
from src.core.extractor import ProductData
from src.utils.logger import logger

class DataExporter:
    @staticmethod
    def to_json(data, filepath, ai_format=False):
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        exp = [p.to_ai_format() for p in data] if ai_format and isinstance(data[0], ProductData) else ([p.model_dump() for p in data] if isinstance(data[0], ProductData) else data)
        with open(filepath, 'w', encoding='utf-8') as f: json.dump(exp, f, indent=2, ensure_ascii=False)
        logger.info(f"💾 Saved JSON: {filepath} ({len(exp)} records)")
    
    @staticmethod
    def to_csv(data, filepath):
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame([p.model_dump() for p in data])
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"💾 Saved CSV: {filepath} ({len(df)} records)")
    
    @staticmethod
    def export_multiple(data, base_name, formats=['json'], ai_format=True):
        res = []
        if 'json' in formats: p=f"output/{base_name}.json"; DataExporter.to_json(data, p, ai_format); res.append(p)
        if 'csv' in formats: p=f"output/{base_name}.csv"; DataExporter.to_csv(data, p); res.append(p)
        return res
