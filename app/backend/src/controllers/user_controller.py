from flask import Blueprint, request, jsonify

import services.user_service as service
import controllers.controller_helper as hp

user_blueprint = Blueprint('user_blueprint', __name__)

@user_blueprint.route('/user/add', methods=['POST'])
def add_user():
    try:
        data = request.get_json()
        result = service.add_user(data)
        return jsonify(result), 201
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user/update', methods=['PUT'])
def update_user():
    try:
        data = request.get_json()
        result = service.update_user(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user/update/password', methods=['PUT'])
def update_user_password():
    try:
        data = request.get_json() 
        result = service.update_user_password(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@user_blueprint.route('/user/delete', methods=['DELETE'])
def del_user():
    try:
        initiator_id = request.args.get("initiator_id", type=str)
        user_id = request.args.get("user_id", type=str)
        result = service.del_user(initiator_id, user_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/user', methods=['GET'])
def get_user():
    try:
        user_id = request.args.get("user_id")
        result = service.get_user(user_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@user_blueprint.route('/users', methods=['GET'])
def get_users():
    try:
        result = service.get_users()
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)