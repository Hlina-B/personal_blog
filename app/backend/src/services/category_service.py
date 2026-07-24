from datetime import datetime
from models.schemas import Category, Persistance
import database.data_layer.rw as db
import services.article_service as article_service
import services.service_helper as hp

def add_category(name: str, parent_id: str):
    name = capitalized_id(name)
    parent_id = capitalized_id(parent_id)

    if name is None:
        raise ValueError("Category name must have a value")
    
    categories = db.load(Persistance.CATEGORY, Persistance.CATEGORY_FILE, Category)

    if (parent_id is not None and len(parent_id) > 0) and not __validate_two_levels(parent_id, categories):
        raise ValueError("Category can have a maximum of two levels. Parent -> child")
    
    if categories.get(name) is not None:
        raise ValueError("Category already exists")
    
    category = Category(name, parent_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), None)
    categories.setdefault(name, category)
    
    db.save(Persistance.CATEGORY, Persistance.CATEGORY_FILE, categories)
    return "Category Sucessfully Added."


def del_category(id: str): 
    id = capitalized_id(id)
    if id is None:
        raise ValueError("Category id is required.")
    
    categories = db.load(Persistance.CATEGORY, Persistance.CATEGORY_FILE, Category)
    category: Category = categories.get(id)
    if category is None:
        raise KeyError("The record does not exist for a given id.")
    
    if __check_article_category_ref(id):
        raise ValueError("The category cannot be deleted as it is being referenced by article(s)")
    
    if category.parent_id is None:
        child_categories = [v for v in categories.values() if id == v.parent_id]
        for child_category in child_categories:
            categories.pop(child_category.id)
    
    categories.pop(id)

    db.save(Persistance.CATEGORY, Persistance.CATEGORY_FILE, categories)
    return "Category Sucessfully Deleted Including Child Categories (if any)."

def get_category(id: str):
    if id is None:
        raise ValueError("Category id is required.")
    
    id = capitalized_id(id)
    categories = db.load(Persistance.CATEGORY, Persistance.CATEGORY_FILE, Category)
    category: Category = categories.get(id)
    if category is None:
        raise KeyError("The record does not exist for a given id.")
    return category

def get_categories():
    return db.load(Persistance.CATEGORY, Persistance.CATEGORY_FILE, Category)

def __validate_two_levels(parent_id, categories: dict[str, Category]) -> bool:
    parent = categories.get(parent_id)
    if parent is None:
        raise ValueError("None existance parent category. Please create the parent category first.")
    
    if parent.parent_id is not None:
        return False
    return True

def __check_article_category_ref(category_id: str) -> bool:
    category_path = hp.get_file_dir_path(category_id)
    articles = article_service.get_articles(category_path)
    return len(articles) > 0

def capitalized_id(id):
    if id is not None and isinstance(id, str):
        return id.capitalize()
    return id
