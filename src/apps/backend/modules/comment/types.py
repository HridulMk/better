from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CommentErrorCode:
    NOT_FOUND: str = "COMMENT_ERR_01"
    BAD_REQUEST: str = "COMMENT_ERR_02"


@dataclass(frozen=True)
class CreateCommentParams:
    task_id: str
    author: str
    comment: str


@dataclass(frozen=True)
class UpdateCommentParams:
    comment_id: str
    author: Optional[str] = None
    comment: Optional[str] = None

