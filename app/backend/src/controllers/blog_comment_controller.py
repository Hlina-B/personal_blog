from flask import Blueprint, request, jsonify

import services.blog_comment_service as service
import controllers.helper as hp

comment_blueprint = Blueprint('comment_blueprint', __name__)

@comment_blueprint.route("/comment/add", methods=['POST'])
def add_comment():
    try:
        data = request.get_json()
        result = service.add_comment(data)
        return jsonify(result), 200
    except Exception as e:
        hp.error_return(e)

@comment_blueprint.route("/comment/update", methods=['PUT'])
def update_comment():
    try:
        data = request.get_json()
        result = service.update_comment(data)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@comment_blueprint.route("/comment/delete", methods=['DELETE'])
def del_comment():
    try:
        id = request.args.get("id", type=int)
        article_id = request.args.get("article_id")
        user_id = request.args.get("user_id")
        result = service.del_comment(id, user_id, article_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)
    
@comment_blueprint.route("/comment", methods=['GET'])
def get_comments():
    try:
        user_id = request.args.get("user_id")
        article_id = request.args.get("article_id")
        result = service.get_comments(user_id, article_id)
        return jsonify(result), 200
    except Exception as e:
        return hp.error_return(e)