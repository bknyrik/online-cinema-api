from pydantic import BaseModel


class DirectorNotFoundSchema(BaseModel):
    detail: str = "Director with id 999 not found"


class StarNotFoundSchema(BaseModel):
    detail: str = "Star with id 999 not found"


class StarExistsSchema(BaseModel):
    detail: str = "Star with name 'Star' exists"


class StarIdInvalidTypeSchema(BaseModel):
    detail: list[dict] = [
        {
            "type": "int_parsing",
            "loc": [
                "path",
                "star_id"
            ],
            "msg": (
                "Input should be a valid integer, "
                "unable to parse string as an integer"
            ),
            "input": "not a number"
        }
    ]
