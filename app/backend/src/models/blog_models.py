from typing import Final
from dataclasses import dataclass
from enum import Enum

class Role(Enum):
    ADMIN = "admin"
    AUTHOR = "author"
    # GUEST = "guest" 

@dataclass
class User:
    id: str
    firstname: str
    lastname: str
    password: str
    role: str
    is_deleted: bool
    created_date: str
    update_date: str

@dataclass
class Category:
    id: str # This is the name of the category
    parent_id: str | None
    created_date: str
    update_date: str

@dataclass
class Article:
    id: int
    user_id: str
    category_id: str 
    heading: str
    sub_heading: str
    body: str
    tags: list[str]
    reference: list[str]
    created_date: str
    update_date: str
    

@dataclass
class Comment:
    id: int
    article_id: int
    user_id: str
    comment: str
    created_date: str
    update_date: str
    parent_id: int | None

class Persistance:
    COMMENT: Final[str] = "comments"
    CATEGORY: Final[str] = "category"
    ARTICLE: Final[str] = "articles"
    USER: Final[str] = "users"
    USER_FILE: Final[str] = "users.json"
    CATEGORY_FILE: Final[str] = "categories.json"
    PERMISSION_FILE: Final[str] = "permission.json"

    