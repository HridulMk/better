from flask import Blueprint

from modules.comment.rest_api.comment_view import CommentView


class CommentRouter:
    @staticmethod
    def create_route(*, blueprint: Blueprint) -> Blueprint:
        blueprint.add_url_rule(
            "/tasks/<task_id>/comments",
            view_func=CommentView.list_comments,
            methods=["GET"]
        )
        blueprint.add_url_rule(
            "/tasks/<task_id>/comments",
            view_func=CommentView.create_comment,
            methods=["POST"]
        )
        blueprint.add_url_rule(
            "/tasks/<task_id>/comments/<comment_id>",
            view_func=CommentView.update_comment,
            methods=["PUT"]
        )
        blueprint.add_url_rule(
            "/tasks/<task_id>/comments/<comment_id>",
            view_func=CommentView.delete_comment,
            methods=["DELETE"]
        )

        return blueprint
