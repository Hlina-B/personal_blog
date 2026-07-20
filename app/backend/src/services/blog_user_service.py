import re
import bcrypt
from dataclasses import fields
from datetime import datetime

from models.blog_models import User, Persistance, Role
import database.data_layer.blog_rw as db

def add_user(user):
    __validate_user(user)
    id = user.get("id")
    __validate_user_id(id)
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    existing_user = users.get(id)
    if existing_user is not None:
        raise ValueError("User already exists.")
    
    password = __decode_password(user.get("password"))
    new_user = User(id, user.get("firstname"), user.get("lastname"), password, Role.AUTHOR.value, False, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), None)
    users.setdefault(new_user.id, new_user)
    db.save(Persistance.USER, Persistance.USER_FILE, list(users.values()))
    return "User added sucessfully."

def update_user(user):
    id = user.get("id")
    __validate_user_id(id)
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    existing_user: User = users.get(id)
    if existing_user is None:
        raise ValueError("User doesn't exist. Please check user id")
    
    firstname = user.get("firstname")
    lastname = user.get("lastname")
    role = user.get("role")

    if existing_user.firstname == firstname and existing_user.lastname == lastname and existing_user.role == role:
        raise ValueError("There is nothing to update.")

    if firstname is not None and len(firstname) > 0:
        existing_user.firstname = firstname
    if lastname is not None and len(lastname) > 0:
        existing_user.lastname = lastname
    if role is not None and role in Role:
        existing_user.role = role
    
    db.save(Persistance.USER, Persistance.USER_FILE, list(users.values()))
    return "User updated sucessfully."

def update_user_password(detail):
    id = detail.get("id") 
    new_password = detail.get("password")
    if (id is None or len(id) == 0) or  (new_password is None or len(id) == 0):
        raise ValueError("User id, and new_password must be provided.")
    
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    user: User = users.get(id)
    if user is None:
        raise ValueError("User doesn't exist. Please check user id")
    
    new_p = __decode_password(new_password)

    if bcrypt.checkpw(new_p.encode('utf-8'), user.password.encode('utf-8')):
        raise ValueError("New password cannot be the same as old password")
    
    user.password = new_p
    db.save(Persistance.USER, Persistance.USER_FILE, list(users.values()))
    return "User password updated sucessfully."


def del_user(initiator_id, user_id):
    if (initiator_id is None or len(initiator_id) == 0) or (user_id is None or len(user_id) == 0):
        raise ValueError("Both initiator id and user id must be provided.")
    
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    user: User = users.get(user_id)
    if user is None:
        raise ValueError("User doesn't exist for the given id.")
    
    user.is_deleted = True
    db.save(Persistance.USER, Persistance.USER_FILE, list(users.values()))
    return "User Deleted sucessfully."


def get_user(id):
    if id is None or len(id) == 0:
        raise ValueError("User id must have a value.")
    
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    user: User = users.get(id)
    if user is None:
        raise ValueError("User doesn't exist for the given id.")
    
    return user

def get_users():
    return db.load(Persistance.USER, Persistance.USER_FILE, User)

def __decode_password(password: str)-> str:
    password_byte = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_byte, salt)
    return hashed_bytes.decode('utf-8')

def __validate_user(user):
    user_fields = [field.name for field in fields(User)]
    for k, v in user.items():
        if not (k in user_fields):
            raise AttributeError("Unknown attribute have been provided")
        
        if not (k == "created_date" or k == "update_date" or k == "role" or k == "is_deleted"):
            if v is None or len(v) == 0:
                raise ValueError(f"User {k} must have a value")
            
def __validate_user_id(id: str):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if id is not None and not re.match(pattern, id):
        raise ValueError("User id must have a valid email")
    
