# do auth and permission: during login and add_user, we call the controllers, with the response create session and send back the response

from functools import wraps
from flask import request, Response, jsonify

import security.session as sen
import database.data_layer.rw as db
from models.schemas import User

def required_authentication(fun):
    @wraps(fun)
    def decorator(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        token = auth_header.replace("Bearer ", "").strip() if auth_header else None
        session = sen.get_session(token)
        user_id = request.args.get("user_id")

        if (session and user_id) and session["user_id"] == user_id:
            return jsonify({"token": token}), 200

        response, http_code = fun(*args, **kwargs)
        
        if isinstance(response, Response):
            return response, http_code
        
        if not response:
            return jsonify({"error": "User Account Issue Wrapper"}), 500
        
        user: User = response
        permissions = db.LOADED_PERMISSIONS
        if not permissions:
            return jsonify({"error": "Repository Exceptiion While Loadding Permission."}), 500

        token: str = sen.create_session(user.id, permissions.get(user.role))
        return jsonify({"token": token}), http_code
    return decorator

def require_authorization(permission_needed: str = None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get("Authorization")
            if not auth_header:
                return jsonify({"error": "Missing authorization token"}), 401
            
            token = auth_header.replace("Bearer ", "").strip()
            
            session = sen.get_session(token)
            if not session:
                return jsonify({"error": "Invalid or expired token"}), 401
            
            permissions = session["permissions"]
            contr, action = permission_needed.split(":") if permission_needed else (None, None)

            has_modifying_permission = False
            if contr in ("article", "comment"):
                user_id = request.args.get("user_id")
                if user_id is None:
                    data = request.get_json()
                    user_id = data.get("user_id")
                    
                if user_id:
                    has_modifying_permission = session["user_id"] != user_id

            if (contr and action not in permissions[contr]) or has_modifying_permission:
                return jsonify({"error": "Forbidden: insufficient permissions"}), 403
            
            request.current_user_id = session["user_id"]
            return f(*args, **kwargs)
        return decorated_function
    return decorator