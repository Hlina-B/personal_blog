from dataclasses import asdict
import json
import os

import database.data_layer.db_helper as hp
from models.schemas import Article, User, Persistance

def load_permission() -> dict:
    path = hp.get_path(Persistance.USER, Persistance.PERMISSION_FILE)
    if os.path.exists(path) and os.path.getsize(path):
        with open(path, 'r', encoding='utf-8') as file:
            return json.load(file)
    return {}

def load(file_dir: str, filename: str, class_type) -> dict:
    path = hp.get_path(file_dir, filename)
    if os.path.exists(path) and os.path.getsize(path):
        with open(path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return {v["id"]:class_type(**v) for k, v in data.items()}
    return {}

def save(file_dir: str, filename: str, data: dict):
    if len(data) == 0:
        raise ValueError("Empty data cannot be persisted.")
    
    path = hp.get_path(file_dir, filename)
    temp_path = path.with_suffix('.tmp')

    try:
        with open(temp_path, 'w', encoding='utf-8') as file:
            json.dump({str(v.id):asdict(v) for v in data.values()}, file, indent=4, ensure_ascii=False)
        os.replace(temp_path, path)
    except Exception as e:
        temp_path.unlink(missing_ok=True)
        raise e

def delete_file(file_dir: str, filename: str):
    path = hp.get_path(file_dir, filename)
    path.unlink(missing_ok=True)      

def load_articles(category_p: str = None) -> dict[str, dict[str, Article]]:
    users: dict[str, User] = load(Persistance.USER, Persistance.USER_FILE, User)
    result = {}
    for path, sub_dirs, files in hp.scan_files(category_path = category_p):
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

LOADED_PERMISSIONS = load_permission()