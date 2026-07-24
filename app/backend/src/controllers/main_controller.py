from flask import Flask, Response, request, jsonify
from flask_cors import CORS

from controllers.blog_category_controller import category_blueprint
from controllers.blog_user_controller import user_blueprint
from controllers.blog_article_controller import article_blueprint
from controllers.blog_comment_controller import comment_blueprint

app = Flask(__name__)
app.json.ensure_ascii = False
app.register_blueprint(category_blueprint)
app.register_blueprint(user_blueprint)
app.register_blueprint(article_blueprint)
app.register_blueprint(comment_blueprint)

CORS(app)

