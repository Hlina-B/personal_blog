from models.schemas import Category, User, Persistance
import services.category_service as cservice
import services.user_service as uservices

def get_id(data: dict) -> int:
    return max(data.keys(), default=0) + 1

def get_file_dir_path(category_id: str, user_id: str = None) -> str:
    category: Category = cservice.get_category(category_id)
    if category is None:
        raise ValueError("Provided category id doesn't exist.")
    
    category_path = category.id
    if category.parent_id is not None:
        category_parent: Category = cservice.get_category(category.parent_id)
        category_path = f"{category_parent.id}/{category_path}"
    
    if user_id is not None and len(user_id) > 0:
        user_id_for_path = user_id.replace("@", "_").replace('.', '_')
        category_path = f"{category_path}/{user_id_for_path}"

    return f"{Persistance.ARTICLE}/{category_path}"

def check_if_user_isactive(user_id):
    user: User = uservices.get_user(user_id)
    if user is None:
        raise ValueError("User Doesn't exist for the given user id.")
    
    if user.is_deleted:
        raise ValueError("User is not Active. The account is being deleted.")
    
def field_validation(fields, obj: dict, required_feilds: set):
    for k in obj.keys():
        if not (k in fields):
            raise AttributeError("Unknown attribute have been provided")
        
    for k in required_feilds:
        if obj[k] is None or len(str(obj[k])) == 0:
                raise ValueError(f"User {k} must have a value")