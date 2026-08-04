from flask import Blueprint, request, jsonify

from models.schemas import PermissionParams
from security.auth import require_authorization
import services.article_service as service
import controllers.controller_helper as hp

article_blueprint = Blueprint('article_blueprint', __name__)

@article_blueprint.route("/article/add", methods=['POST'])
@require_authorization(permission_needed=PermissionParams.ARTICLE_CREATE)
def add_article():
    try:
        data = request.get_json()
        result = service.add_article(data)
        return jsonify(result), 201
    except Exception as e:
        return hp.error_return(e)

@article_blueprint.route("/article/update", methods=['PUT'])
@require_authorization(permission_needed=PermissionParams.ARTICLE_UPDATE)
def update_article():
    try:
        data = request.get_json()
        result = service.update_article(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@article_blueprint.route("/article/delete", methods=['DELETE'])
@require_authorization(permission_needed=PermissionParams.ARTICLE_DELETE)
def del_article():
    try:
        article_id = request.args.get("id")
        user_id = request.args.get("user_id")
        category_id = request.args.get("category_id")
        result = service.del_article(article_id, user_id, category_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@article_blueprint.route("/article", methods=['GET'])
def get_articles():
    try:
        user_id = request.args.get("user_id")
        category_id = request.args.get("category_id")
        result = service.get_articles(category_id, user_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)

@article_blueprint.route("/article/user", methods=['GET'])
def get_article():
    try:
        article_id = request.args.get("id")
        user_id = request.args.get("user_id")
        category_id = request.args.get("category_id")
        result = service.get_article(category_id, user_id, article_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)