from copy import deepcopy

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload
from boto3.exceptions import Boto3Error

from src.database.models import cinema as models
from src.database.models.accounts import UserModel
from src.database.models.shopping import OrderItemModel
from src.repositories import cinema as repositories
from src.repositories.accounts import NotificationRepository
from src.services import mixins
from src.services.s3 import S3Service


class MovieService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin,
    mixins.SearchItemsMixin,
    mixins.SortingItemsMixin,
    mixins.FilterItemsMixin
):

    def __init__(self) -> None:
        self.model_type = models.MovieModel
        self.movie_repository = repositories.MovieRepository()
        self.genre_repository = repositories.GenreRepository()
        self.star_repository = repositories.StarRepository()
        self.director_repository = repositories.DirectorRepository()
        self.certification_repository = repositories.CertificationRepository()
        self.notification_repository = NotificationRepository()

    async def handle_movie_data_parent_objects(
        self,
        db: AsyncSession,
        data: dict
    ) -> dict:
        relations_repositories = {
            "genres": self.genre_repository,
            "stars": self.star_repository,
            "directors": self.director_repository,
            "certification": self.certification_repository
        }
        data_copy = deepcopy(data)

        for key, value in data.items():
            match key:
                case "genres" | "stars" | "directors":
                    items = await relations_repositories[key].aget_by_ids(
                        db=db,
                        ids=data_copy[key]
                    )

                    self.validate_items_by_ids_not_found(
                        items=items,
                        ids=data[key],
                        item_type=key.capitalize()
                    )
                    data_copy[key] = items
                case "certification":
                    certification = (
                        await relations_repositories[key].aget_by_id(
                            db=db,
                            id_=data[key]
                        )
                    )
                    self.validate_item_by_id_not_found(
                        item=certification,
                        id_=data[key],
                        item_type=key.capitalize()
                    )
                    data_copy["certification_id"] = data_copy.pop(key)

        return data_copy


    async def get_movie_list(
        self,
        db: AsyncSession,
        query_params: dict
    ) -> dict:
        try:
            pagination_data, filter_data, search_data, sort_data = (
                self.get_pagination_data(query_params),
                self.get_filter_data(query_params),
                self.get_search_data(query_params),
                self.get_sort_data(query_params)
            )

            filter_expressions = self.get_filter_expressions(filter_data)
            search_expressions = self.get_search_expressions(search_data)
            sort_columns = self.get_sort_columns(sort_data, [self.model_type.id])

            limit, offset = self.get_limit_offset(pagination_data)
            total_movies = await self.movie_repository.acount(
                db=db,
                expressions=filter_expressions + search_expressions
            )
            total_pages = self.get_total_pages(
                total_movies,
                pagination_data["per_page"]
            )

            self.validate_page_not_found(
                page=pagination_data["page"],
                total_pages=total_pages,
                total_items=total_movies
            )

            movies = list(
                await self.movie_repository.aget_all(
                    db=db,
                    load_relationships=[
                        joinedload(self.model_type.genres),
                        joinedload(self.model_type.stars),
                        joinedload(self.model_type.directors),
                        joinedload(self.model_type.certification)
                    ],
                    offset=offset,
                    limit=limit,
                    expressions=filter_expressions + search_expressions,
                    order_by_columns=sort_columns
                ),
            )

            prev_page, next_page = (
                self.get_prev_next_urls_pages(
                    "/api/cinema/movies/",
                    page=pagination_data["page"],
                    total_pages=total_pages,
                    query_params=query_params
                )
            )
            return {
                "movies": movies,
                "total_movies": total_movies,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with movies"
            )


    async def get_detail_movie(self, db: AsyncSession, movie_id: int) -> models.MovieModel:
        try:
            movie = await self.movie_repository.aget_by_id(
                db=db,
                id_=movie_id,
                load_relationships=[
                    joinedload(self.model_type.genres),
                    joinedload(self.model_type.stars),
                    joinedload(self.model_type.directors),
                    joinedload(self.model_type.certification)
                ]
            )

            self.validate_item_by_id_not_found(
                item=movie,
                id_=movie_id,
                item_type="Movie"
            )

            return movie
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting movie"
            )

    async def create_movie(
        self,
        db: AsyncSession,
        data: dict
    ) -> models.MovieModel:
        try:
            movie = await self.movie_repository.aget_by(
                db=db,
                expressions=[
                    self.model_type.name == data["name"],
                    self.model_type.year == data["year"],
                    self.model_type.time == data["time"]
                ]
            )

            self.validate_item_by_attrs_exists(
                item=movie,
                attrs={
                    "name": data["name"],
                    "year": data["year"],
                    "time": data["time"]
                },
                item_type="Movie"
            )

            data = await self.handle_movie_data_parent_objects(
                db=db,
                data=data
            )

            movie = await self.movie_repository.acreate(
                db=db,
                data=data
            )

            await db.commit()
            await db.refresh(
                instance=movie,
                attribute_names=(
                    "certification",
                    "stars",
                    "directors",
                    "genres"
                )
            )
            return movie
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while creating movie"
            )

    async def update_movie(
        self,
        db: AsyncSession,
        movie_id: int,
        data: dict
    ) -> models.MovieModel:
        try:
            movie = await self.movie_repository.aget_by_id(
                db=db,
                id_=movie_id,
                load_relationships=[
                    joinedload(self.model_type.certification),
                    joinedload(self.model_type.genres),
                    joinedload(self.model_type.stars),
                    joinedload(self.model_type.directors)
                ]
            )

            self.validate_item_by_id_not_found(
                item=movie,
                id_=movie_id,
                item_type="Movie"
            )

            if data.get("name") and data.get("year") and data.get("time"):
                another_movie = await self.movie_repository.aget_by(
                    db=db,
                    expressions=[
                        self.model_type.name == data["name"],
                        self.model_type.year == data["year"],
                        self.model_type.time == data["time"]
                    ]
                )

                self.validate_item_by_attrs_with_another_item_exists(
                    item=movie,
                    another_item=another_movie,
                    attrs={
                        "name": data["name"],
                        "year": data["year"],
                        "time": data["time"],
                    },
                    item_type="Movie"
                )

            data = await self.handle_movie_data_parent_objects(
                db=db,
                data=data
            )

            await self.movie_repository.aupdate(
                db=db,
                instance=movie,
                data=data
            )
            await db.commit()
            await db.refresh(movie)
            return movie
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while updating movie"
            )

    async def delete_movie(
        self,
        db: AsyncSession,
        movie_id: int,
        current_user: UserModel
    ) -> None:
        try:
            movie = await self.movie_repository.aget_by_id(
                db=db,
                id_=movie_id,
                load_relationships=[
                    joinedload(self.model_type.order_items)
                    .joinedload(OrderItemModel.order)
                ]
            )

            self.validate_item_by_id_not_found(
                item=movie,
                id_=movie_id,
                item_type="Movie"
            )

            if movie.is_purchased:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Can't delete movie, because it's purchased"
                )

            if movie.cart_items:
                await self.notification_repository.acreate(
                    db=db,
                    data={
                        "user_id": current_user.id,
                        "text": (
                            f"Movie {repr(movie.name)} in users' carts: " +
                            ", ".join(
                                f"'{cart_item.cart_id}'"
                                for cart_item in movie.cart_items
                            )
                        )
                    }
                )
                await db.commit()
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Can't delete movie because it's in users' carts"
                )

            await self.movie_repository.adelete(db, movie)
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while movie deletion"
            )

    async def upload_movie_image(
        self,
        movie_id: int,
        db: AsyncSession,
        s3_service: S3Service,
        data: dict
    ) -> dict:
        try:
            movie = await self.movie_repository.aget_by_id(
                db=db,
                id_=movie_id
            )

            self.validate_item_by_id_not_found(movie, movie_id, "Movie")

            if not data.get("image") and movie.image:
                s3_service.delete_image(movie.image)
                movie.image = None
                await db.commit()

            elif data.get("image"):
                if movie.image:
                    s3_service.delete_image(movie.image)

                image_key = s3_service.upload_image(
                    identifier=movie_id,
                    image=data["image"],
                    image_prefix="movie",
                    key_prefix="Movies",
                    extra_args={
                        "ContentType": data["image"].content_type,
                        "ContentDisposition": "inline"
                    }
                )
                movie.image = image_key
                await db.commit()

            return {"image": movie.image}
        except (SQLAlchemyError, Boto3Error):
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while uploading movie image"
            )

class CertificationService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin
):

    def __init__(self) -> None:
        self.model_type = models.CertificationModel
        self.certification_repository = repositories.CertificationRepository()

    async def get_certification_list(
        self,
        query_params: dict,
        db: AsyncSession
    ) -> dict:
        try:
            pagination_data = self.get_pagination_data(query_params)

            limit, offset = self.get_limit_offset(pagination_data)
            total_certifications = await self.certification_repository.acount(db)
            total_pages = self.get_total_pages(
                total_items=total_certifications,
                per_page=pagination_data["per_page"]
            )

            self.validate_page_not_found(
                page=pagination_data["page"],
                total_items=total_certifications,
                total_pages=total_pages
            )

            certifications = await self.certification_repository.aget_all(
                db=db,
                limit=limit,
                offset=offset,
                order_by_columns=[self.model_type.id]
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/cinema/certifications/",
                page=pagination_data["page"],
                total_pages=total_pages,
                query_params=query_params
            )

            return {
                "certifications": certifications,
                "total_certifications": total_certifications,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "An error occurred while getting"
                    "list with certifications"
                )
            )

    async def get_certification_detail(
        self,
        db: AsyncSession,
        certification_id: int
    ) -> models.CertificationModel:
        try:
            certification = await self.certification_repository.aget_by_id(
                db=db,
                id_=certification_id
            )

            self.validate_item_by_id_not_found(
                item=certification,
                id_=certification_id,
                item_type="Certification"
            )

            return certification
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting the certification"
            )

    async def create_certification(
        self,
        db: AsyncSession,
        data: dict
    ) -> models.CertificationModel:
        try:
            certification = await self.certification_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_exists(
                item=certification,
                attrs=data,
                item_type="Certification"
            )

            certification = await self.certification_repository.acreate(
                db=db,
                data=data
            )

            await db.commit()
            return certification
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while certification creation"
            )

    async def update_certification(
        self,
        db: AsyncSession,
        certification_id: int,
        data: dict
    ) -> models.CertificationModel:
        try:
            certification = await self.certification_repository.aget_by_id(
                db=db,
                id_=certification_id
            )

            self.validate_item_by_id_not_found(
                item=certification,
                id_=certification_id,
                item_type="Certification"
            )

            another_certification = await self.certification_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_with_another_item_exists(
                item=certification,
                another_item=another_certification,
                attrs=data,
                item_type="Certification"
            )

            await self.certification_repository.aupdate(
                db=db,
                instance=certification,
                data=data
            )

            await db.commit()
            return certification
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while updating certification"
            )

    async def delete_certification(
        self,
        db: AsyncSession,
        certification_id: int
    ) -> None:
        try:
            certification = await self.certification_repository.adelete_by_id(
                db=db,
                id_=certification_id
            )

            self.validate_item_by_id_not_found(
                item=certification,
                id_=certification_id,
                item_type="Certification"
            )
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while certification deletion"
            )


class GenreService(
    mixins.ModelItemsMixin,
    mixins.PaginationLimitOffsetMixin
):

    def __init__(self) -> None:
        self.model_type = models.GenreModel
        self.genre_repository = repositories.GenreRepository()

    async def get_genre_list(
        self,
        query_params: dict,
        db: AsyncSession
    ) -> dict:
        try:
            pagination_data = self.get_pagination_data(query_params)

            total_genres = await self.genre_repository.acount(db)
            total_pages = self.get_total_pages(
                total_items=total_genres,
                per_page=pagination_data["per_page"]
            )
            limit, offset = self.get_limit_offset(pagination_data)

            self.validate_page_not_found(
                page=pagination_data["page"],
                total_pages=total_pages,
                total_items=total_genres
            )

            genres = list(
                await self.genre_repository.aget_all_with_movie_count(
                    db=db,
                    offset=offset,
                    limit=limit,
                )
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/cinema/genres/",
                page=pagination_data["page"],
                total_pages=total_pages,
                query_params=query_params
            )
            return {
                "genres": genres,
                "total_genres": total_genres,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with genres"
            )

    async def get_genre_detail(
        self,
        db: AsyncSession,
        genre_id: int
    ) -> models.GenreModel:
        try:
            genre = await self.genre_repository.aget_by_id(
                db=db,
                id_=genre_id,
                load_relationships=[joinedload(self.model_type.movies)]
            )

            self.validate_item_by_id_not_found(genre, genre_id, "Genre")

            return genre
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting the genre"
            )

    async def create_genre(
        self,
        db: AsyncSession,
        data: dict,
    ) -> models.GenreModel:
        try:
            genre = await self.genre_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_exists(
                item=genre,
                attrs=data,
                item_type="Genre"
            )

            created_genre = await self.genre_repository.acreate(
                db=db,
                data=data
            )
            await db.commit()
            return created_genre
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while genre creation"
            )

    async def update_genre(
        self,
        db: AsyncSession,
        genre_id: int,
        data: dict
    ) -> models.GenreModel:
        try:
            genre = await self.genre_repository.aget_by_id(
                db=db,
                id_=genre_id
            )

            self.validate_item_by_id_not_found(genre, genre_id, "Genre")

            another_genre = await self.genre_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_with_another_item_exists(
                item=genre,
                another_item=another_genre,
                attrs=data,
                item_type="Genre"
            )

            await self.genre_repository.aupdate(db, genre, data)
            await db.commit()
            return genre
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERnAL_SERVER_ERROR,
                detail="An error occurred while genre updating"
            )

    async def delete_genre(
        self,
        db: AsyncSession,
        genre_id: int
    ) -> None:
        try:
            genre = await self.genre_repository.adelete_by_id(
                db=db,
                id_=genre_id
            )

            self.validate_item_by_id_not_found(genre, genre_id, "Genre")

            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while genre deletion"
            )


class StarService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin
):

    def __init__(self) -> None:
        self.model_type = models.StarModel
        self.star_repository = repositories.StarRepository()

    async def get_star_list(
        self,
        query_params: dict,
        db: AsyncSession
    ) -> dict:
        try:
            pagination_data = self.get_pagination_data(query_params)

            limit, offset = self.get_limit_offset(pagination_data)
            total_stars = await self.star_repository.acount(db)
            total_pages = self.get_total_pages(
                total_items=total_stars,
                per_page=pagination_data["per_page"]
            )

            self.validate_page_not_found(
                page=pagination_data["page"],
                total_pages=total_pages,
                total_items=total_stars
            )

            stars = await self.star_repository.aget_all(
                db=db,
                limit=limit,
                offset=offset,
                order_by_columns=[self.model_type.id]
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/cinema/stars/",
                page=pagination_data["page"],
                total_pages=total_pages,
                query_params=pagination_data
            )

            return {
                "stars": stars,
                "total_stars": total_stars,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with stars"
            )

    async def get_star_detail(
        self,
        db: AsyncSession,
        star_id: int
    ) -> models.StarModel:
        try:
            star = await self.star_repository.aget_by_id(
                db=db,
                id_=star_id
            )

            self.validate_item_by_id_not_found(star, star_id, "Star")

            return star
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting the star"
            )

    async def create_star(
        self,
        db: AsyncSession,
        data: dict
    ) -> models.StarModel:
        try:
            star = await self.star_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_exists(
                item=star,
                attrs=data,
                item_type="Star"
            )

            star = await self.star_repository.acreate(
                db=db,
                data=data
            )

            await db.commit()
            return star
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while star creation"
            )

    async def update_star(
        self,
        db: AsyncSession,
        data: dict,
        star_id: int
    ) -> models.StarModel:
        try:
            star = await self.star_repository.aget_by_id(
                db=db,
                id_=star_id
            )

            self.validate_item_by_id_not_found(
                item=star,
                id_=star_id,
                item_type="Star"
            )

            another_star = await self.star_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_with_another_item_exists(
                item=star,
                another_item=another_star,
                attrs=data,
                item_type="Star"
            )

            await self.star_repository.aupdate(db, star, data)
            await db.commit()
            return star
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while star updating"
            )

    async def delete_star(
        self,
        db: AsyncSession,
        star_id: int
    ) -> None:
        try:
            star = await self.star_repository.adelete_by_id(
                db=db,
                id_=star_id
            )

            self.validate_item_by_id_not_found(star, star_id, "Star")

            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while star deletion"
            )


class DirectorService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin
):
    def __init__(self) -> None:
        self.model_type = models.DirectorModel
        self.director_repository = repositories.DirectorRepository()

    async def get_director_list(
        self,
        query_params: dict,
        db: AsyncSession,
    ) -> dict:
        try:
            pagination_data = self.get_pagination_data(query_params)

            limit, offset = self.get_limit_offset(pagination_data)
            total_directors = await self.director_repository.acount(db)
            total_pages = self.get_total_pages(
                total_items=total_directors,
                per_page=pagination_data["per_page"]
            )

            self.validate_page_not_found(
                page=pagination_data["page"],
                total_pages=total_pages,
                total_items=total_directors
            )

            directors = await self.director_repository.aget_all(
                db=db,
                limit=limit,
                offset=offset,
                order_by_columns=[self.model_type.id]
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/cinema/directors/",
                page=pagination_data["page"],
                total_pages=total_pages,
                query_params=query_params
            )

            return {
                "directors": directors,
                "total_directors": total_directors,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with directors"
            )

    async def get_director_detail(
        self,
        db: AsyncSession,
        director_id: int
    ) -> models.DirectorModel:
        try:
            director = await self.director_repository.aget_by_id(
                db=db,
                id_=director_id
            )

            self.validate_item_by_id_not_found(
                item=director,
                id_=director_id,
                item_type="Director"
            )

            return director
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting the director"
            )

    async def create_director(
        self,
        db: AsyncSession,
        data: dict
    ) -> models.DirectorModel:
        try:
            director = await self.director_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_exists(
                item=director,
                attrs=data,
                item_type="Director"
            )

            director = await self.director_repository.acreate(
                db=db,
                data=data
            )
            await db.commit()
            return director
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while director creation"
            )

    async def update_director(
        self,
        db: AsyncSession,
        data: dict,
        director_id: int
    ) -> models.DirectorModel:
        try:
            director = await self.director_repository.aget_by_id(
                db=db,
                id_=director_id
            )

            self.validate_item_by_id_not_found(
                item=director,
                id_=director_id,
                item_type="Director"
            )

            another_director = await self.director_repository.aget_by(
                db=db,
                expressions=[self.model_type.name == data["name"]]
            )

            self.validate_item_by_attrs_with_another_item_exists(
                item=director,
                another_item=another_director,
                attrs=data,
                item_type="Director"
            )

            await self.director_repository.aupdate(db, director, data)
            await db.commit()
            return director
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while director updating"
            )

    async def delete_director(
        self,
        director_id: int,
        db: AsyncSession,
    ) -> None:
        try:
            director = await self.director_repository.adelete_by_id(
                db=db,
                id_=director_id
            )

            self.validate_item_by_id_not_found(
                item=director,
                id_=director_id,
                item_type="Director"
            )

            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while director deletion"
            )
