from typing import List

from modules.comment.internal.store.comment_model import CommentModel
from modules.comment.internal.store.comment_reader import CommentReader
from modules.comment.internal.store.comment_writer import CommentWriter
from modules.comment.types import CreateCommentParams, UpdateCommentParams


class CommentService:
    @staticmethod
    def create_comment(*, params: CreateCommentParams) -> CommentModel:
        return CommentWriter.create_comment(params=params)

    @staticmethod
    def list_comments(*, task_id: str) -> List[CommentModel]:
        return CommentReader.get_comments_by_task(task_id=task_id)

    @staticmethod
    def update_comment(*, params: UpdateCommentParams) -> CommentModel:
        return CommentWriter.update_comment(params=params)

    @staticmethod
    def delete_comment(*, comment_id: str) -> bool:
        return CommentWriter.delete_comment(comment_id=comment_id)
