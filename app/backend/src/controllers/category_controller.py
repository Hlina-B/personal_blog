from flask import Blueprint, request, jsonify

import services.category_service as service
import controllers.controller_helper as hp

category_blueprint = Blueprint('category_blueprint', __name__)

@category_blueprint.route('/category/add', methods=['POST'])
def add_category():
    try:
        data = request.get_json()
        result = service.add_category(data.get("name"), data.get("parent_id"))
        return jsonify(result), 201
    except Exception as e:
        return hp.error_return(e)

@category_blueprint.route('/category/delete', methods=['DELETE'])
def delete_category():
    try:
        id = request.args.get('id', type=str)
        result = service.del_category(id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@category_blueprint.route('/category', methods=['GET'])
def get_category():
    try:
        id = request.args.get('id', type=str)
        result = service.get_category(id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)


@category_blueprint.route('/categories', methods=['GET'])
def get_categories():
    try:
        result = service.get_categories()
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)