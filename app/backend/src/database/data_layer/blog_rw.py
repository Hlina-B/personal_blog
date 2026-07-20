from pathlib import Path
from dataclasses import asdict
import json
import os

from database.data_layer.helper import get_path, scan_files
from models.blog_models import Article, Persistance

def load_permission() -> dict:
    path = get_path(Persistance.USER, Persistance.PERMISSION_FILE)
    return load(path, dict)

def load(file_dir: str, filename: str, class_type) -> dict:
    path = get_path(file_dir, filename)
    if os.path.exists(path) and os.path.getsize(path):
        with open(path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return {v["id"]:class_type(**v) for k, v in data.items()}
    return {}

def save(file_dir: str, filename: str, data: list):
    if len(data) == 0:
        raise ValueError("Empty data cannot be persisted.")
    
    path = get_path(file_dir, filename)
    class_type = type(data[0])
    existing_file = load(file_dir, filename, class_type)

    with open(path, 'w', encoding='utf-8') as file:
        try:
            json.dump({str(v.id):asdict(v) for v in data}, file, indent=4, ensure_ascii=False)  
        except Exception as e:
            file.seek(0)
            file.truncate()
            json.dump({str(k):asdict(v) for k, v in existing_file.items()}, file, indent=4, ensure_ascii=False)
            raise e  

         

def load_articles(category_p: str = None) -> dict[list[dict[str, Article]]]:
    result = {}
    for path, files in scan_files(category_path = category_p):
        articles = []
        for filename in files:
            article = load(path / filename, Article)
            if len(article) > 0:
                articles.append(article)
        if len(articles) > 0:
            result.setdefault(path, articles)
    return result 

