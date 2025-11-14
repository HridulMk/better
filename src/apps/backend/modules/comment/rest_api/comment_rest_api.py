from modules.comment.rest_api.comment_router import comment_bp

def init_comment_api(app):
    app.register_blueprint(comment_bp)
