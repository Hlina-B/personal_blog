from dataclasses import fields
from datetime import datetime


from models.schemas import Comment, Persistance
import services.service_helper as hp
import database.data_layer.rw as db

COMMENT_FIELDS = {field.name for field in fields(Comment)}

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
    db.save(Persistance.COMMENT, filename, comments)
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
    db.save(Persistance.COMMENT, filename, comments)
    return "Comment updated sucessfully."


def del_comment_for_article(article_id):
    filename = __get_filename(article_id)
    db.delete_file(Persistance.COMMENT, filename)
    return "Comment has been deleted for article"

def del_comment(id, article_id):
    if id is None or article_id is None:
        raise ValueError("Comment id and article id all are required.")
    
    filename = __get_filename(article_id)
    comments = db.load(Persistance.COMMENT, filename, Comment)
    comments.pop(id, None)

    db.save(Persistance.COMMENT, filename, comments)
    return "Comment deleted sucessfully."


def get_comments(article_id):
    if article_id is None:
        raise ValueError("Article id is required.")
    
    filename = __get_filename(article_id)
    return db.load(Persistance.COMMENT, filename, Comment)

def __get_filename(article_id: str) -> str:
    article_id_for_path = article_id.replace('-', '_')
    return f"{article_id_for_path}_comment{Persistance.JSON}"

def __validate_comment(comment):
    for k, v in comment.items():
        if not (k in COMMENT_FIELDS):
            raise AttributeError("Unknown attribute have been provided")
        
        if k == "user_id" or k == "article_id" or k == "comment":
            if v is None or len(v) == 0:
                raise ValueError(f"User {k} must have a value")