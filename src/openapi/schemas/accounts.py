from pydantic import BaseModel


class NotAuthenticatedSchema(BaseModel):
    detail: str = "Not authenticated"


class IsNotModeratorOrAdminSchema(BaseModel):
    detail: str = "User is not a moderator/admin to perform this action"
