from dataclasses import fields
from datetime import datetime

import uuid

from models.schemas import Article, Persistance
import database.data_layer.rw as db
import services.service_helper as hp
import services.comment_service as comment

ARTICLE_FIELDS = {field.name for field in fields(Article)}

def add_article(article):
    __validate_article(article)
    user_id = article.get("user_id")
    hp.check_if_user_isactive(user_id)

    article_id = str(uuid.uuid4())
    category_id = article.get("category_id")
    heading = article.get("heading")
    body = article.get("body")
    sub_heading = article.get("sub_heading")
    tags = list(__string_to_set(article.get("tags")))
    reference = list(__string_to_set(article.get("reference")))
    dir_path = hp.get_file_dir_path(category_id, user_id)
    created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    article = Article(article_id, user_id, category_id, heading, sub_heading, body, tags, reference, created_date, None)
    filename = __get_filename(article_id)

    db.save(dir_path, filename, {article.id: article})
    return "Article added sucessfully."

def update_article(article):
    user_id = article.get("user_id")
    hp.check_if_user_isactive(user_id)

    article_id = article.get("id")
    if article_id is None:
        raise ValueError("Article id must be provided.")
    
    filename = __get_filename(article_id)
    category_id = article.get("category_id")
    dir_path = hp.get_file_dir_path(category_id, user_id)
    articles: dict[str, Article] = db.load(dir_path, filename, Article)
    key = next(iter(articles))
    existing_article = articles.get(key)

    if existing_article is None:
        raise ValueError("Provided user or category id or both don't exist.")

    heading = article.get("heading")
    body = article.get("body")
    sub_heading = article.get("sub_heading")
    tags = list(__string_to_set(article.get("tags")))
    reference = list(__string_to_set(article.get("reference")))
    update_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if heading is not None and len(heading) > 0:
        existing_article.heading = heading
    
    if body is not None and len(body) > 0:
        existing_article.body = body

    if sub_heading is not None:
        existing_article.sub_heading = sub_heading

    if tags is not None:
        if existing_article.tags is not None:
            existing_article.tags.extend(tags)
        else:
            existing_article.tags = tags

    if reference is not None:
        if existing_article.reference is not None:
            existing_article.reference.extend(reference)
        else:
           existing_article.reference = reference
    
    existing_article.update_date = update_date
    db.save(dir_path, filename, {existing_article.id: existing_article})
    return "Article Updated Sucessfully"


def del_article(article_id, user_id, category_id):
    if article_id is None:
        raise ValueError("Article id must be provided.")
    
    hp.check_if_user_isactive(user_id)
    dir_path = hp.get_file_dir_path(category_id, user_id)
    filename = __get_filename(article_id)
    article = db.load(dir_path, filename, Article)
    if not len(article):
        raise ValueError("Article doesn't exist.")
    
    db.delete_file(dir_path, filename)
    result = comment.del_comment_for_article(article_id)
    return f"Article deleted sucessfully. {result} as well."

def get_article(category_id, user_id, article_id):
    if category_id is None or user_id is None or article_id is None:
        raise ValueError("Article, category, and user ids all are required")
    
    dir_path = hp.get_file_dir_path(category_id, user_id)
    filename = __get_filename(article_id)
    return db.load(dir_path, filename, Article)

def get_articles(category_id = None, user_id = None) -> dict[str, dict[str, Article]]:
    try:
        dir_path = hp.get_file_dir_path(category_id, user_id)
    except:
        dir_path = None
    finally:
        return db.load_articles(dir_path)

def __string_to_set(data: str) -> set:
    if isinstance(data, str) and len(data) > 0:
        return set(data.split(","))
    
def __validate_article(article):
    for k, v in article.items():
        if not (k in ARTICLE_FIELDS):
            raise AttributeError("Unknown attribute have been provided")
        
        if k == "user_id" or k == "category_id" or k == "heading" or k == "body":
            if v is None or len(v) == 0:
                raise ValueError(f"User {k} must have a value")

    
def __get_filename(article_id) -> str:
    article_id_for_path = article_id.replace('-', '_')
    return f"{article_id_for_path}{Persistance.JSON}"
