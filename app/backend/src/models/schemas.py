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
    id: str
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
    comment: str
    created_date: str
    update_date: str
    parent_id: int | None
    article_id: str
    user_id: str

class Persistance:
    COMMENT: Final[str] = "comments"
    CATEGORY: Final[str] = "category"
    ARTICLE: Final[str] = "articles"
    USER: Final[str] = "users"
    USER_FILE: Final[str] = "users.json"
    CATEGORY_FILE: Final[str] = "categories.json"
    PERMISSION_FILE: Final[str] = "permission.json"
    JSON: Final[str] = ".json"

class PermissionParams:
    ARTICLE_CREATE: Final[str] = "article:create"
    ARTICLE_UPDATE: Final[str] = "article:update"
    ARTICLE_DELETE: Final[str] = "article:delete"
    USER_CREATE: Final[str] = "user:create"
    USER_UPDATE: Final[str] = "user:update"
    USER_UPDATE_ROLE: Final[str] = "user:update_role"
    USER_UPDATE_PASSWORD: Final[str] = "user:update_password"
    USER_DELETE: Final[str] = "user:delete"
    USER_GET: Final[str] = "user:read"
    USERS_GET: Final[str] = "user:read_users"
    CATEGORY_CREATE: Final[str] = "category:create"
    CATEGORY_DELETE: Final[str] = "category:delete"
    CATEGORY_GET: Final[str] = "category:read"
    CATEGORYS_GET: Final[str] = "category:read_categories"
    COMMENT_CREATE: Final[str] = "comment:create"
    COMMENT_UPDATE: Final[str] = "comment:update"
    COMMENT_DELETE: Final[str] = "comment:delete"
    

    