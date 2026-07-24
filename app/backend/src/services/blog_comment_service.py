from dataclasses import fields
from datetime import datetime


from models.blog_models import Comment, Persistance
import services.helper as hp
import database.data_layer.blog_rw as db

def add_comment(comment):
    __validate_comment(comment)
    user_id = comment.get("user_id")
    hp.check_if_user_isactive(user_id)
    article_id = comment.get("article_id")

    filename = __get_filename(article_id)
    comments = db.load(Persistance.COMMENT, filename, Comment)
    id = hp.get_id(comments)
    user_comment = comment.get("comment")
    parent_id = comment.get("parent_id")
    created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    comment_obj = Comment(id, user_comment, created_date, None, parent_id, article_id, user_id)
    comments.setdefault(id, comment_obj)
    db.save(Persistance.COMMENT, filename, list(comments.values()))
    return "Comment added sucessfully."


def update_comment(comment):
    id = comment.get("id")
    if id is None:
        raise ValueError("Comment id is required for update")
    
    __validate_comment(comment)
    user_id = comment.get("user_id")
    hp.check_if_user_isactive(user_id)
    article_id = comment.get("article_id")

    filename = __get_filename(article_id)
    comments = db.load(Persistance.COMMENT, filename, Comment)
    comm: Comment = comments.get(id)
    if comm is None:
        raise ValueError("Comment doesn't exist")
    
    comm.comment = comment.get("comment")
    db.save(Persistance.COMMENT, filename, list(comments.values()))
    return "Comment updated sucessfully."


def del_comment(id, user_id, article_id):
    if id is None or user_id is None or article_id is None:
        raise ValueError("Comment id, user id, and article id all are required.")
    
    filename = __get_filename(article_id)
    comments = db.load(Persistance.COMMENT, filename, Comment)
    comments.pop(id, None)

    db.save(Persistance.COMMENT, filename, list(comments.values()))
    return "Comment deleted sucessfully."


def get_comments(user_id, article_id):
    if user_id is None or article_id is None:
        raise ValueError("User id, and article id both are required.")
    
    filename = __get_filename(article_id)
    return db.load(Persistance.COMMENT, filename, Comment)

def __get_filename(article_id: str) -> str:
    return article_id + "_comment" + Persistance.JSON

def __validate_comment(comment):
    comment_fields = [field.name for field in fields(Comment)]
    for k, v in comment.items():
        if not (k in comment_fields):
            raise AttributeError("Unknown attribute have been provided")
        
        if k == "user_id" or k == "article_id" or k == "comment":
            if v is None or len(v) == 0:
                raise ValueError(f"User {k} must have a value")