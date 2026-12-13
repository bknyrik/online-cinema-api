from fastapi.openapi.models import Example


STAR_NAME_IS_TOO_SHORT_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "string_too_short",
                "loc": [
                    "body",
                    "name"
                ],
                "msg": "String should have at least 3 characters",
                "input": "",
                "ctx": {"min_length": 3}
            }
        ]
    }
)
