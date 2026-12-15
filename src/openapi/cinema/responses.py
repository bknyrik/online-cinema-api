from fastapi import status

from src.openapi.cinema import schemas as cinema
from src.openapi.accounts import schemas as accounts
from src.openapi.cinema import examples
from src.openapi.pagination.schemas import PageNotFoundSchema
from src.openapi.pagination.examples import PAGINATION_INVALID_QUERY_EXAMPLES


GENRE_LIST_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {"model": PageNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": PAGINATION_INVALID_QUERY_EXAMPLES
            }
        }
    }
}


GENRE_DETAIL_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {
        "model": cinema.GenreNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.GenreIdInvalidTypeSchema
    }
}


CREATE_GENRE_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {
        "model": cinema.GenreExistsSchema
    },
    status.HTTP_401_UNAUTHORIZED: {
        "model": accounts.NotAuthenticatedSchema
    },
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.UPDATE_GENRE_INVALID_DATA_EXAMPLES
            }
        }
    }
}

UPDATE_GENRE_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {
        "model": cinema.GenreExistsSchema
    },
    status.HTTP_401_UNAUTHORIZED: {
        "model": accounts.NotAuthenticatedSchema
    },
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_404_NOT_FOUND: {
        "model": cinema.GenreNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.UPDATE_GENRE_INVALID_DATA_EXAMPLES
            }
        }
    }
}


DELETE_GENRE_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {
        "model": accounts.NotAuthenticatedSchema
    },
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_404_NOT_FOUND: {
        "model": cinema.GenreNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.GenreIdInvalidTypeSchema
    }
}


CERTIFICATION_LIST_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {
        "model": PageNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": PAGINATION_INVALID_QUERY_EXAMPLES
            }
        }
    }
}

DETAIL_CERTIFICATION_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {
        "model": cinema.CertificationNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.CertificationIdInvalidTypeSchema
    }
}


CREATE_CERTIFICATION_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {
        "model": cinema.CertificationExistsSchema,
    },
    status.HTTP_401_UNAUTHORIZED: {
        "model": accounts.NotAuthenticatedSchema
    },
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.CERTIFICATION_UPDATE_INVALID_DATA_EXAMPLES
            }
        }
    }
}


UPDATE_CERTIFICATION_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {
        "model": cinema.CertificationExistsSchema,
    },
    status.HTTP_401_UNAUTHORIZED: {
        "model": accounts.NotAuthenticatedSchema
    },
    status.HTTP_403_FORBIDDEN: {
        "model": accounts.IsNotModeratorOrAdminSchema
    },
    status.HTTP_404_NOT_FOUND: {
        "model": cinema.CertificationNotFoundSchema
    },
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.CERTIFICATION_UPDATE_INVALID_DATA_EXAMPLES
            }
        }
    }
}


DELETE_CERTIFICATION_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_404_NOT_FOUND: {"model": cinema.CertificationNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.CertificationIdInvalidTypeSchema
    }
}


LIST_DIRECTOR_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {"model": PageNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": PAGINATION_INVALID_QUERY_EXAMPLES
            }
        }
    }
}


DETAIL_DIRECTOR_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {"model": cinema.DirectorNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.DirectorIdInvalidTypeSchema
    }
}


CREATE_DIRECTOR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {"model": cinema.DirectorExistsSchema},
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.DIRECTOR_CREATE_INVALID_DATA_EXAMPLES
            }
        }
    }
}

UPDATE_DIRECTOR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {"model": cinema.DirectorExistsSchema},
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_404_NOT_FOUND: {"model": cinema.DirectorNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.DIRECTOR_CREATE_INVALID_DATA_EXAMPLES
            }
        }
    }
}

DELETE_DIRECTOR_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_404_NOT_FOUND: {"model": cinema.DirectorNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.DirectorIdInvalidTypeSchema
    }
}


LIST_STAR_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {"model": PageNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": PAGINATION_INVALID_QUERY_EXAMPLES
            }
        }
    }
}


DETAIL_STAR_RESPONSES = {
    status.HTTP_404_NOT_FOUND: {"model": cinema.StarNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.StarIdInvalidTypeSchema
    }
}


CREATE_STAR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {"model": cinema.StarExistsSchema},
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.STAR_CREATE_INVALID_DATA_EXAMPLES
            }
        }
    }
}


UPDATE_STAR_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: {"model": cinema.StarExistsSchema},
    status.HTTP_401_UNAUTHORIZED: {"model": accounts.NotAuthenticatedSchema},
    status.HTTP_403_FORBIDDEN: {"model": accounts.IsNotModeratorOrAdminSchema},
    status.HTTP_404_NOT_FOUND: {"model": cinema.StarNotFoundSchema},
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "content": {
            "application/json": {
                "examples": examples.STAR_UPDATE_INVALID_DATA_EXAMPLES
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
    status.HTTP_422_UNPROCESSABLE_CONTENT: {
        "model": cinema.StarIdInvalidTypeSchema,
    }
}
