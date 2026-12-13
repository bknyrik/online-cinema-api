from fastapi import status

from src.openapi.cinema import schemas as cinema
from src.openapi.accounts import schemas as accounts
from src.openapi.cinema import examples


UPDATE_STAR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {"model": cinema.StarExistsSchema},
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_404_NOT_FOUND: {"model": cinema.StarNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": {
                    "Name is too short": examples.STAR_NAME_IS_TOO_SHORT_EXAMPLE,
                    "Name is too long": examples.STAR_NAME_IS_TOO_LONG_EXAMPLE,
                    "Field name is required": examples.FIELD_NAME_IS_REQUIRED_EXAMPLE,
                }
            }
        }
    }
}


DELETE_STAR_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_404_NOT_FOUND: {"model": cinema.StarNotFoundSchema},
}
