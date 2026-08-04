from flask import Blueprint, request, jsonify

from models.schemas import PermissionParams
from security.auth import require_authorization
import services.comment_service as service
import controllers.controller_helper as hp

comment_blueprint = Blueprint('comment_blueprint', __name__)

@comment_blueprint.route("/comment/add", methods=['POST'])
@require_authorization(permission_needed=PermissionParams.COMMENT_CREATE)
def add_comment():
    try:
        data = request.get_json()
        result = service.add_comment(data)
        return jsonify(result), 201
    except Exception as e:
        return hp.error_return(e)

@comment_blueprint.route("/comment/update", methods=['PUT'])
@require_authorization(permission_needed=PermissionParams.COMMENT_UPDATE)
def update_comment():
    try:
        data = request.get_json()
        result = service.update_comment(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@comment_blueprint.route("/comment/delete", methods=['DELETE'])
@require_authorization(permission_needed=PermissionParams.COMMENT_DELETE)
def del_comment():
    try:
        id = request.args.get("id", type=int)
        article_id = request.args.get("article_id")
        result = service.del_comment(id, article_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@comment_blueprint.route("/comment", methods=['GET'])
def get_comments():
    try:
        article_id = request.args.get("article_id")
        result = service.get_comments(article_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)