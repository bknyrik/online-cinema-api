from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.settings import settings
from src.database.models import shopping as models
from src.database.models.accounts import UserModel
from src.database.models.cinema import MovieModel
from src.repositories import shopping as repositories
from src.repositories.cinema import MovieRepository
from src.repositories.accounts import NotificationRepository
from src.services import mixins, payment, s3


class CartService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin
):

    def __init__(self) -> None:
        self.model_type = models.CartModel
        self.cart_repository = repositories.CartRepository()
        self.cart_item_repository = repositories.CartItemRepository()

    async def get_cart_list(
        self,
        db: AsyncSession,
        pagination_data: dict
    ) -> dict:
        try:
            limit, offset = self.get_limit_offset(pagination_data)

            total_carts = await self.cart_repository.acount(
                db=db
            )
            total_pages = self.get_total_pages(total_carts, pagination_data["per_page"])

            carts = await self.cart_repository.aget_all_with_count_cart_items(
                db=db,
                limit=limit,
                offset=offset
            )
            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/shopping/carts/",
                page=pagination_data["page"],
                query_params=pagination_data,
                total_pages=total_pages
            )
            return {
                "carts": carts,
                "total_carts": total_carts,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with carts"
            )

    async def get_cart_detail(
        self,
        db: AsyncSession,
        cart_id: int
    ) -> models.CartModel:
        try:
            cart = await self.cart_repository.aget_by(
                db=db,
                expressions=[self.model_type.id == cart_id],
                load_relationships=[
                    joinedload(self.model_type.cart_items)
                    .joinedload(models.CartItemModel.movie)
                    .joinedload(MovieModel.genres),
                ]
            )

            self.validate_item_by_id_not_found(
                item=cart,
                item_type="Cart",
                id_=cart_id
            )

            return cart
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting cart"
            )

    async def get_current_user_cart(
        self,
        db: AsyncSession,
        current_user: UserModel
    ) -> models.CartModel:
        try:
            cart = await self.cart_repository.aget_by(
                db=db,
                expressions=[self.model_type.user_id == current_user.id],
                load_relationships=[
                    joinedload(self.model_type.cart_items)
                    .joinedload(models.CartItemModel.movie)
                    .joinedload(MovieModel.genres),
                ]
            )
            return cart
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting current user cart"
            )

    async def clear_current_user_cart(
        self,
        db: AsyncSession,
        current_user: UserModel
    ) -> None:
        try:
            cart = await self.cart_repository.aget_by(
                db=db,
                expressions=[self.model_type.user_id == current_user.id],
                load_relationships=[
                    joinedload(self.model_type.cart_items)
                ]
            )
            cart.cart_items.clear()
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while cleaning current user cart"
            )


class CartItemService(
    mixins.ModelItemsMixin,
    mixins.UserPermissionsMixin
):

    def __init__(self) -> None:
        self.model_type = models.CartItemModel
        self.cart_item_repository = repositories.CartItemRepository()
        self.movie_repository = MovieRepository()
        self.notification_repository = NotificationRepository()

    async def create_cart_item(
        self,
        db: AsyncSession,
        data: dict,
        current_user: UserModel
    ) -> models.CartItemModel:
        try:
            movie = await self.movie_repository.aget_by_id(
                db=db,
                id_=data["movie_id"],
                load_relationships=[
                    joinedload(MovieModel.order_items)
                    .joinedload(models.OrderItemModel.order)
                ]
            )

            self.validate_item_by_id_not_found(
                id_=data["movie_id"],
                item=movie,
                item_type="Movie"
            )

            if any(
                oi.order.status == "paid" for oi in movie.order_items
                if oi.order.user_id == current_user.id
            ):
                await self.notification_repository.acreate(
                    db=db,
                    data={
                        "user_id": current_user.id,
                        "text": (
                            f"Buying movie {movie.name} twice is not allowed"
                        )
                    }
                )
                await db.commit()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Can't add movie to cart because it's purchased"
                )

            cart_item = await self.cart_item_repository.aget_by(
                db=db,
                expressions=[
                    self.model_type.movie_id == data["movie_id"],
                    self.model_type.cart_id == current_user.cart.id
                ]
            )

            self.validate_item_by_attrs_exists(
                item=cart_item,
                attrs=data,
                item_type="Cart item"
            )

            cart_item = await self.cart_item_repository.acreate(
                db=db,
                data=data | {"cart_id": current_user.cart.id}
            )

            await db.commit()
            await db.refresh(cart_item)

            cart_item = await self.cart_item_repository.aget_by_id(
                db=db,
                id_=cart_item.id,
                load_relationships=[
                    joinedload(self.model_type.movie)
                    .joinedload(MovieModel.genres)
                ]
            )

            return cart_item
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while adding movie to cart"
            )

    async def delete_cart_item(
        self,
        db: AsyncSession,
        cart_item_id: int,
        current_user: UserModel
    ) -> None:
        try:
            cart_item = await self.cart_item_repository.aget_by_id(
                db=db,
                id_=cart_item_id
            )

            self.validate_item_by_id_not_found(
                item=cart_item,
                id_=cart_item_id,
                item_type="Cart item"
            )

            self.belongs_to_user_or_is_admin_or_moderator(
                current_user=current_user,
                child_object=cart_item,
                child_object_type="Cart item"
            )

            await self.cart_item_repository.adelete(db, cart_item)
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while cart item deletion"
            )


class OrderService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin,
    mixins.FilterItemsMixin,
    mixins.UserPermissionsMixin
):

    def __init__(self) -> None:
        self.model_type = models.OrderModel
        self.order_repository = repositories.OrderRepository()
        self.order_item_repository = repositories.OrderItemRepository()
        self.movie_repository = MovieRepository()

    async def get_order_list(
        self,
        db: AsyncSession,
        query_params: dict
    ) -> dict:
        try:
            pagination_data, filter_data = (
                self.get_pagination_data(query_params),
                self.get_filter_data(query_params),
            )
            limit, offset = self.get_limit_offset(pagination_data)
            expressions = self.get_filter_expressions(filter_data)

            total_orders = await self.order_repository.acount(
                db=db,
                expressions=expressions
            )
            total_pages = self.get_total_pages(
                total_items=total_orders,
                per_page=pagination_data["per_page"]
            )

            orders = await self.order_repository.aget_all_with_order_items_count(
                db=db,
                expressions=expressions,
                limit=limit,
                offset=offset
            )
            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/shopping/orders/",
                query_params=query_params,
                page=pagination_data["page"],
                total_pages=total_pages
            )

            return {
                "orders": orders,
                "total_orders": total_orders,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting list with orders"
            )

    async def get_order_detail(
        self,
        db: AsyncSession,
        order_id: int,
        current_user: UserModel
    ) -> models.OrderModel:
        try:
            order = await self.order_repository.aget_by_id(
                db=db,
                id_=order_id,
                load_relationships=[
                    joinedload(self.model_type.order_items)
                    .joinedload(models.OrderItemModel.movie)
                    .joinedload(MovieModel.genres)
                ]
            )

            self.validate_item_by_id_not_found(
                item=order,
                id_=order_id,
                item_type="Order"
            )

            self.belongs_to_user_or_is_admin_or_moderator(
                current_user=current_user,
                child_object=order,
                child_object_type="Order"
            )

            return order
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting order"
            )

    async def get_current_user_order_list(
        self,
        db: AsyncSession,
        query_params: dict,
        current_user: UserModel
    ) -> dict:
        try:
            limit, offset = self.get_limit_offset(query_params)
            expressions = [self.model_type.user_id == current_user.id]
            total_orders = await self.order_repository.acount(
                db=db,
                expressions=expressions
            )
            total_pages = self.get_total_pages(
                total_items=total_orders,
                per_page=query_params["per_page"]
            )

            orders = list(
                await self.order_repository.aget_all_with_order_items_count(
                    db=db,
                    expressions=expressions,
                    limit=limit,
                    offset=offset
                )
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/shopping/orders/me/content/",
                query_params=query_params,
                page=query_params["page"],
                total_pages=total_pages
            )
            return {
                "orders": orders,
                "total_orders": total_orders,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting current user orders"
            )

    async def create_order(
        self,
        db: AsyncSession,
        current_user: UserModel
    ) -> models.OrderModel:
        try:
            if not current_user.cart.cart_items:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User can't create an order from the empty cart"
                )

            movies: list[MovieModel] = [
                cart_item.movie for cart_item in current_user.cart.cart_items
            ]

            for order in current_user.orders:
                for movie in movies:
                    if any(movie.id == oi.movie.id for oi in order.order_items):
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=(
                                f"Movie with id {movie.id} is already"
                                f" in another order by id {order.id}"
                            )
                        )

            order = await self.order_repository.acreate(
                db=db,
                data={
                    "user_id": current_user.id,
                    "total_amount": Decimal("0")
                }
            )

            for movie in movies:
                order_item = await self.order_item_repository.acreate(
                    db=db,
                    data={
                        "movie_id": movie.id,
                        "order_id": order.id,
                        "price_at_order": movie.price
                    }
                )
                order.total_amount += order_item.price_at_order

            await db.commit()

            order = await self.order_repository.aget_by_id(
                db=db,
                id_=order.id,
                load_relationships=[
                    joinedload(self.model_type.order_items)
                    .joinedload(models.OrderItemModel.movie)
                    .joinedload(MovieModel.genres)
                ]
            )

            return order
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while order creation"
            )

    async def cancel_order(
        self,
        db: AsyncSession,
        order_id: int,
        current_user: UserModel
    ) -> None:
        try:
            order = await self.order_repository.aget_by_id(
                db=db,
                id_=order_id
            )

            self.validate_item_by_id_not_found(
                item=order,
                id_=order_id,
                item_type="Order"
            )
            self.belongs_to_user_or_is_admin_or_moderator(
                current_user=current_user,
                child_object=order,
                child_object_type="Order",
            )

            order.status = "CANCELED"
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while canceling the order"
            )

    async def get_purchased_movie_list(
        self,
        current_user: UserModel
    ) -> dict:
        try:
            movies = []

            for order in current_user.orders:
                if order.status == "paid":
                    movies.extend(
                        order_item.movie for order_item in order.order_items
                    )

            return {"movies": movies}
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting purchased movie list"
            )


class PaymentService(
    mixins.PaginationLimitOffsetMixin,
    mixins.ModelItemsMixin,
    mixins.FilterItemsMixin,
    mixins.UserPermissionsMixin
):

    def __init__(self) -> None:
        self.model_type = models.PaymentModel
        self.payment_repository = repositories.PaymentRepository()
        self.payment_item_repository = repositories.PaymentItemRepository()
        self.order_repository = repositories.OrderRepository()

    async def get_payment_list(
        self,
        db: AsyncSession,
        query_params: dict
    ) -> dict:
        try:
            pagination_data, filter_data = (
                self.get_pagination_data(query_params),
                self.get_filter_data(query_params)
            )
            limit, offset = self.get_limit_offset(pagination_data)
            expressions = self.get_filter_expressions(filter_data)
            total_payments = await self.payment_repository.acount(
                db=db,
                expressions=expressions
            )
            total_pages = self.get_total_pages(
                total_items=total_payments,
                per_page=pagination_data["per_page"]
            )

            payments = await self.payment_repository.aget_all_with_items_count(
                db=db,
                expressions=expressions,
                limit=limit,
                offset=offset
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/shopping/payments/me/",
                query_params=query_params,
                page=pagination_data["page"],
                total_pages=total_pages
            )
            return {
                "payments": payments,
                "total_payments": total_payments,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting payment list"
            )

    async def get_current_user_payment_list(
        self,
        query_params: dict,
        db: AsyncSession,
        current_user: UserModel
    ) -> dict:
        try:
            pagination_data = self.get_pagination_data(query_params)
            limit, offset = self.get_limit_offset(pagination_data)
            expressions = [self.model_type.user_id == current_user.id]
            total_payments = await self.payment_repository.acount(
                db=db,
                expressions=expressions
            )
            total_pages = self.get_total_pages(
                total_items=total_payments,
                per_page=pagination_data["per_page"]
            )


            payments = await self.payment_repository.aget_all_with_items_count(
                db=db,
                expressions=expressions,
                limit=limit,
                offset=offset
            )

            prev_page, next_page = self.get_prev_next_urls_pages(
                "/api/shopping/payments/me/",
                query_params=query_params,
                page=pagination_data["page"],
                total_pages=total_pages
            )
            return {
                "payments": payments,
                "total_payments": total_payments,
                "total_pages": total_pages,
                "prev": prev_page,
                "next": next_page
            }
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "An error occurred"
                    "while getting current user payment list"
                )
            )

    async def clear_current_user_payment_list(
        self,
        db: AsyncSession,
        current_user: UserModel
    ) -> None:
        try:
            await self.payment_repository.adelete_by(
                db=db,
                expressions=[self.model_type.user_id == current_user.id]
            )
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "An error occurred while "
                    "clearing current user payment list"
                )
            )

    async def get_payment_detail(
        self,
        db: AsyncSession,
        payment_id: int,
        current_user: UserModel
    ) -> models.PaymentModel:
        try:
            payment = await self.payment_repository.aget_by_id(
                db=db,
                id_=payment_id,
                load_relationships=[
                    joinedload(self.model_type.payment_items)
                ]
            )

            self.validate_item_by_id_not_found(
                item=payment,
                id_=payment_id,
                item_type="Payment"
            )

            self.belongs_to_user_or_is_admin_or_moderator(
                current_user=current_user,
                child_object=payment,
                child_object_type="Payment"
            )

            return payment
        except SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while getting payment detail"
            )

    async def create_payment(
        self,
        db: AsyncSession,
        data: dict,
        stripe_service: payment.StripeService,
        s3_service: s3.S3Service,
        current_user: UserModel
    ) -> dict:
        try:
            order = await self.order_repository.aget_by_id(
                db=db,
                id_=data["order_id"],
                load_relationships=[
                    joinedload(models.OrderModel.user),
                    joinedload(models.OrderModel.order_items)
                    .joinedload(models.OrderItemModel.movie)
                ]
            )

            self.validate_item_by_id_not_found(
                item=order,
                id_=data["order_id"],
                item_type="Order"
            )

            self.belongs_to_user_or_is_admin_or_moderator(
                child_object=order,
                child_object_type="Order",
                current_user=current_user
            )

            if order.status == "canceled":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Order by id '{order.id}' is canceled"
                )

            elif order.status == "paid":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Order by id '{order.id}' is paid"
                )

            order.total_amount = Decimal("0")

            for order_item in order.order_items:
                order_item.price_at_order = order_item.movie.price
                order.total_amount += order_item.price_at_order

            line_items = [
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": order_item.movie.name,
                            "description": order_item.movie.description,
                            "images": (
                                [s3_service.get_image_url(order_item.movie.image)]
                                if order_item.movie.image is not None else []
                            )
                        },
                        "unit_amount_decimal": order_item.price_at_order,
                    },
                    "quantity": 1
                }
                for order_item in order.order_items
            ]
            success_url = (
                f"{settings.LINK_PAYMENT_SUCCESS}"
                + "?session_id={CHECKOUT_SESSION_ID}"
            )

            checkout_session = await stripe_service.create_checkout_session(
                params={
                    "success_url": success_url,
                    "line_items": line_items,
                    "mode": "payment",
                    "customer_email": order.user.email,
                    "metadata": {
                        "order_id": order.id
                    }
                }
            )

            payment = await self.payment_repository.acreate(
                db=db,
                data={
                    "user_id": order.user_id,
                    "order_id": order.id,
                    "external_payment_id": checkout_session.id,
                    "amount": order.total_amount
                }
            )

            for order_item in order.order_items:
                await self.payment_item_repository.acreate(
                    db=db,
                    data={
                        "payment_id": payment.id,
                        "order_item_id": order_item.id,
                        "price_at_payment": order_item.price_at_order
                    }
                )

            await db.commit()
            await db.refresh(payment, ("payment_items",))

            return {"payment_url": checkout_session.url}
        except SQLAlchemyError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while payment creation"
            )
