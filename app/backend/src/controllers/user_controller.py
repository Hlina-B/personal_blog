from flask import Blueprint, request, jsonify

from security.auth import require_authorization, required_authentication
from models.schemas import PermissionParams
import services.user_service as service
import controllers.controller_helper as hp

user_blueprint = Blueprint('user_blueprint', __name__)

@user_blueprint.route("/user/login", methods=['GET'])
@required_authentication
def login_user():
    try:
        user_id = request.args.get("user_id")
        password = request.args.get("password")
        result = service.login_user(user_id, password)
        return (result, 200)
    except Exception as e:
        return hp.error_return(e)
    
@user_blueprint.route("/user/logout", methods=['GET'])
@required_authentication
def logout_user():
    try:
        user_id = request.args.get("user_id")
        result = service.logout_user(user_id)
        return (result, 200)
    except Exception as e:
        return hp.error_return(e)
    
@user_blueprint.route('/user/add', methods=['POST'])
@required_authentication
def add_user():
    try:
        data = request.get_json()
        result = service.add_user(data)
        return (result, 201)
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user/update', methods=['PUT'])
@require_authorization(permission_needed=PermissionParams.USER_UPDATE)
def update_user():
    try:
        data = request.get_json()
        result = service.update_user(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user/update/password', methods=['PUT'])
@require_authorization(permission_needed=PermissionParams.USER_UPDATE_PASSWORD)
def update_user_password():
    try:
        data = request.get_json() 
        result = service.update_user_password(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@user_blueprint.route('/user/update/role', methods=['PUT'])
@require_authorization(permission_needed=PermissionParams.USER_UPDATE_ROLE)
def update_user_role():
    try:
        user_id = request.args.get("user_id", type=str)
        role = request.args.get("role", type=str)
        result = service.update_user_role(user_id, role)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user/delete', methods=['DELETE'])
@require_authorization(permission_needed=PermissionParams.USER_DELETE)
def del_user():
    try:
        user_id = request.args.get("user_id", type=str)
        result = service.del_user(user_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user', methods=['GET'])
@require_authorization(permission_needed=PermissionParams.USER_GET)
def get_user():
    try:
        user_id = request.args.get("user_id")
        result = service.get_user(user_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/users', methods=['GET'])
@require_authorization(permission_needed=PermissionParams.USERS_GET)
def get_users():
    try:
        result = service.get_users()
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
