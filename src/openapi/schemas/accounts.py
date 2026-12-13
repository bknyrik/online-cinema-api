from pydantic import BaseModel


class NotAuthenticatedSchema(BaseModel):
    detail: str = "Not authenticated"
