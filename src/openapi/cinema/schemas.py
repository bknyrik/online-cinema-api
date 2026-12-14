from copy import deepcopy

from pydantic import BaseModel


_PARAMETER_ID_HAS_INVALID_TYPE_VALUE = [
    {
        "type": "int_parsing",
        "loc": None,
        "msg": (
            "Input should be a valid integer, "
            "unable to parse string as an integer"
        ),
        "input": "not a number"
    }
]


class GenreExistsSchema(BaseModel):
    detail: str = "Genre with name 'Genre' exists"


class GenreIdInvalidTypeSchema(BaseModel):
    detail: list[dict] = deepcopy(_PARAMETER_ID_HAS_INVALID_TYPE_VALUE)
    detail[0]["loc"] = ["path", "genre_id"]


class GenreNotFoundSchema(BaseModel):
    detail: str = "Genre with id 0 not found"


class CertificationNotFoundSchema(BaseModel):
    detail: str = "Director with id 999 not found"


class CertificationIdInvalidTypeSchema(BaseModel):
    detail: list[dict] = deepcopy(_PARAMETER_ID_HAS_INVALID_TYPE_VALUE)
    detail[0]["loc"] = ["path", "certification_id"]


class CertificationExistsSchema(BaseModel):
    detail: str = "Certification with name 'Certification' exists"


class DirectorNotFoundSchema(BaseModel):
    detail: str = "Director with id 999 not found"


class DirectorIdInvalidTypeSchema(BaseModel):
    detail: list[dict] = deepcopy(_PARAMETER_ID_HAS_INVALID_TYPE_VALUE)
    detail[0]["loc"] = ["path", "director_id"]


class DirectorExistsSchema(BaseModel):
    detail: str = "Director with name 'Director' exists"


class StarNotFoundSchema(BaseModel):
    detail: str = "Star with id 999 not found"


class StarExistsSchema(BaseModel):
    detail: str = "Star with name 'Star' exists"


class StarIdInvalidTypeSchema(BaseModel):
    detail: list[dict] = deepcopy(_PARAMETER_ID_HAS_INVALID_TYPE_VALUE)
    detail[0]["loc"] = ["path", "star_id"]
