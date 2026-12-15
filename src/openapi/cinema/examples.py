from fastapi.openapi.models import Example

from src.openapi.cinema.schemas import (
    StarIdInvalidTypeSchema,
    DirectorIdInvalidTypeSchema,
    CertificationIdInvalidTypeSchema,
    GenreIdInvalidTypeSchema
)


def _get_field_name_is_too_short_value(**kwargs) -> dict:
    value = {
        "detail": [
            {
                "type": "string_too_short",
                "loc": ["body", "name"],
                "msg": None,
                "input": "",
                "ctx": None
            }
        ]
    }
    value["detail"][0].update(kwargs)
    return value


def _get_field_name_is_too_long_value(**kwargs) -> dict:
    value = {
        "detail": [
            {
                "type": "string_too_long",
                "loc": ["body", "name"],
                "msg": None,
                "input": "ExampleExample...",
                "ctx": None
            }
        ]
    }
    value["detail"][0].update(kwargs)
    return value


FIELD_NAME_IS_REQUIRED_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "missing",
                "loc": ["body", "name"],
                "msg": "Field required",
                "input": {}
            }
        ]
    }
)

FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "string_type",
                "loc": [
                    "body",
                    "name"
                ],
                "msg": "Input should be a valid string",
                "input": 1
            }
        ]
    }
)

GENRE_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value=_get_field_name_is_too_short_value(
        msg="String should have at least 3 characters",
        ctx={"min_length": 3}
    )
)

GENRE_NAME_IS_TOO_LONG_EXAMPLE = Example(
    value=_get_field_name_is_too_long_value(
        msg="String should have at most 64 characters",
        ctx={"max_length": 64}
    )
)

GENRE_ID_HAS_INVALID_TYPE_EXAMPLE = Example(
    value=GenreIdInvalidTypeSchema().model_dump()
)

CREATE_GENRE_INVALID_DATA_EXAMPLES = {
    "Name is too short": GENRE_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": GENRE_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE,
}

UPDATE_GENRE_INVALID_DATA_EXAMPLES = {
    "Name is too short": GENRE_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": GENRE_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE,
    "Parameter genre_id has invalid type": GENRE_ID_HAS_INVALID_TYPE_EXAMPLE
}

CERTIFICATION_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value=_get_field_name_is_too_short_value(
        msg="String should have at least 1 characters",
        ctx={"min_length": 1}
    )
)

CERTIFICATION_NAME_IS_TOO_LONG_EXAMPLE = Example(
    value=_get_field_name_is_too_long_value(
        msg="String should have at most 10 characters",
        ctx={"max_length": 10}
    )
)

CERTIFICATION_ID_HAS_INVALID_TYPE_EXAMPLE = Example(
    value=CertificationIdInvalidTypeSchema().model_dump()
)

CERTIFICATION_CREATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": CERTIFICATION_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": CERTIFICATION_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE
}

CERTIFICATION_UPDATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": CERTIFICATION_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": CERTIFICATION_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE,
    "Parameter certification_id has invalid type": (
        CERTIFICATION_ID_HAS_INVALID_TYPE_EXAMPLE
    )
}

DIRECTOR_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value=_get_field_name_is_too_short_value(
        msg="String should have at least 5 characters",
        ctx={"min_length": 5}
    )
)

DIRECTOR_NAME_IS_TOO_LONG_EXAMPLE = Example(
    value=_get_field_name_is_too_long_value(
        msg="String should have at most 128 characters",
        ctx={"max_length": 128}
    )
)

DIRECTOR_ID_HAS_INVALID_TYPE_EXAMPLE = Example(
    value=DirectorIdInvalidTypeSchema().model_dump()
)

DIRECTOR_CREATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": DIRECTOR_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": DIRECTOR_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE
}

DIRECTOR_UPDATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": DIRECTOR_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": DIRECTOR_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE,
    "Parameter director_id has invalid type": (
        DIRECTOR_ID_HAS_INVALID_TYPE_EXAMPLE
    )
}

STAR_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value=_get_field_name_is_too_short_value(
        msg="String should have at least 3 characters",
        ctx={"min_length": 3}
    )
)

STAR_NAME_IS_TOO_LONG_EXAMPLE = Example(
    value=_get_field_name_is_too_long_value(
        msg="String should have at most 64 characters",
        ctx={"max_length": 64}
    )
)

STAR_ID_HAS_INVALID_TYPE_EXAMPLE = Example(
    value=StarIdInvalidTypeSchema().model_dump()
)

STAR_CREATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": STAR_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": STAR_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE
}

STAR_UPDATE_INVALID_DATA_EXAMPLES = {
    "Name is too short": STAR_NAME_IS_TOO_SHORT_EXAMPLE,
    "Name is too long": STAR_NAME_IS_TOO_LONG_EXAMPLE,
    "Field name is required": FIELD_NAME_IS_REQUIRED_EXAMPLE,
    "Field name has invalid type": FIELD_NAME_HAS_INVALID_TYPE_EXAMPLE,
    "Parameter star_id has invalid type": STAR_ID_HAS_INVALID_TYPE_EXAMPLE
}
