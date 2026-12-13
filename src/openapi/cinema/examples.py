from fastapi.openapi.models import Example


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

STAR_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "string_too_short",
                "loc": ["body", "name"],
                "msg": "String should have at least 3 characters",
                "input": "",
                "ctx": {"min_length": 3}
            }
        ]
    }
)

STAR_NAME_IS_TOO_LONG_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "string_too_long",
                "loc": ["body", "name"],
                "msg": "String should have at most 64 characters",
                "input": "ExampleExample...",
                "ctx": {"max_length": 64}
            }
        ]
    }
)
