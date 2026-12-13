from fastapi import status

from openapi.schemas import cinema, accounts


DELETE_STAR_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_404_NOT_FOUND: {"model": cinema.StarNotFoundSchema},
}
