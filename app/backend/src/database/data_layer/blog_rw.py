from pathlib import Path
from dataclasses import asdict
import json
import os

from database.data_layer.helper import get_path, scan_files
from models.blog_models import Article, User, Persistance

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

def delete_file(file_dir: str, filename: str):
    path = get_path(file_dir, filename)
    path.unlink(missing_ok=True)      

def load_articles(category_p: str = None) -> dict[str, dict[str, Article]]:
    users: dict[str, User] = load(Persistance.USER, Persistance.USER_FILE, User)
    result = {}
    for path, sub_dirs, files in scan_files(category_path = category_p):
        for filename in files:
            article: dict[str, Article] = load(path, filename, Article)
            if len(article) > 0:
                key = next(iter(article))
                val = article.get(key)
                user: User = users.get(val.user_id)
                update_articles = result.get(str(sub_dirs))
                if user is not None and user.is_deleted == False:
                    result.setdefault(str(sub_dirs), article) if update_articles is None else update_articles.setdefault(key, val)
    return result 

