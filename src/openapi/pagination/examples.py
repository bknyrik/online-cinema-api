from fastapi.openapi.models import Example


PAGE_LESS_THAN_1_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "greater_than_equal",
                "loc": ["query", "page"],
                "msg": "Input should be greater than or equal to 1",
                "input": "0",
                "ctx": {"ge": 1}
            }
        ]
    }
)

PER_PAGE_LESS_THAN_1_EXAMPLE = Example(
    value={
        "detail": [
            {
                "type": "greater_than_equal",
                "loc": [
                    "query",
                    "per_page"
                ],
                "msg": "Input should be greater than or equal to 1",
                "input": "0",
                "ctx": {
                    "ge": 1
                }
            }
        ]
    }
)

PAGINATION_INVALID_QUERY_EXAMPLES = {
    "Page less than 1": PAGE_LESS_THAN_1_EXAMPLE,
    "Per page less than 1": PER_PAGE_LESS_THAN_1_EXAMPLE
}
