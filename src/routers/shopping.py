from fastapi import APIRouter, status

from src.dependencies import authentication, database, services
from src.database.models import shopping as models
from src.schemas import shopping as schemas, pagination


router = APIRouter()


@router.get("/carts/", response_model=schemas.CartListResponseSchema)
async def get_cart_list(
    db: database.AsyncSessionDep,
    cart_service: services.CartServiceDep,
    pagination_data: pagination.PaginationQuery,
    current_user: authentication.CurrentAdminDep
) -> dict:
    return await cart_service.get_cart_list(
        db=db,
        pagination_data=pagination_data.model_dump()
    )


@router.get(
    "/carts/{cart_id}/",
    response_model=schemas.CartDetailResponseSchema
)
async def get_cart_detail(
    cart_id: int,
    db: database.AsyncSessionDep,
    cart_service: services.CartServiceDep,
    current_user: authentication.CurrentAdminDep
) -> models.CartModel:
    return await cart_service.get_cart_detail(
        db=db,
        cart_id=cart_id
    )


@router.get(
    "/carts/me/content/",
    response_model=schemas.CurrentUserCartDetailResponseSchema
)
async def get_current_user_cart(
    db: database.AsyncSessionDep,
    cart_service: services.CartServiceDep,
    current_user: authentication.CurrentUserDep
) -> models.CartModel:
    return await cart_service.get_current_user_cart(
        db=db,
        current_user=current_user
    )


@router.delete("/carts/me/clear/", status_code=status.HTTP_204_NO_CONTENT)
async def clear_current_user_cart(
    db: database.AsyncSessionDep,
    cart_service: services.CartServiceDep,
    current_user: authentication.CurrentUserDep
) -> None:
    return await cart_service.clear_current_user_cart(
        db=db,
        current_user=current_user
    )


@router.post(
    "/cart_items/",
    response_model=schemas.CartItemDetailSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_cart_item(
    db: database.AsyncSessionDep,
    data: schemas.CartItemCreateRequestSchema,
    cart_item_service: services.CartItemServiceDep,
    current_user: authentication.CurrentUserDep
) -> models.CartItemModel:
    return await cart_item_service.create_cart_item(
        db=db,
        data=data.model_dump(),
        current_user=current_user
    )


@router.delete(
    "/cart_items/{cart_item_id}/",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_cart_item(
    cart_item_id: int,
    db: database.AsyncSessionDep,
    cart_item_service: services.CartItemServiceDep,
    current_user: authentication.CurrentUserDep
) -> None:
    return await cart_item_service.delete_cart_item(
        db=db,
        cart_item_id=cart_item_id,
        current_user=current_user
    )


@router.get("/orders/", response_model=schemas.OrderListResponseSchema)
async def get_order_list(
    db: database.AsyncSessionDep,
    order_service: services.OrderServiceDep,
    query_params: schemas.OrderListQuery,
    current_user: authentication.CurrentModeratorOrAdminDep
) -> dict:
    return await order_service.get_order_list(
        db=db,
        query_params=query_params.model_dump()
    )


@router.get(
    "/orders/{order_id}/",
    response_model=schemas.OrderDetailResponseSchema
)
async def get_order_detail(
    order_id: int,
    db: database.AsyncSessionDep,
    order_service: services.OrderServiceDep,
    current_user: authentication.CurrentUserDep
) -> models.OrderModel:
    return await order_service.get_order_detail(
        db=db,
        order_id=order_id,
        current_user=current_user
    )


@router.get(
    "/orders/me/content/",
    response_model=schemas.CurrentUserOrderListResponseSchema,
)
async def get_current_user_order_list(
    db: database.AsyncSessionDep,
    order_service: services.OrderServiceDep,
    query_params: pagination.PaginationQuery,
    current_user: authentication.CurrentUserDep
) -> dict:
    return await order_service.get_current_user_order_list(
        db=db,
        query_params=query_params.model_dump(),
        current_user=current_user
    )


@router.post(
    "/orders/",
    response_model=schemas.OrderDetailResponseSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_order(
    db: database.AsyncSessionDep,
    order_service: services.OrderServiceDep,
    current_user: authentication.CurrentUserDep
) -> models.OrderModel:
    return await order_service.create_order(
        db=db,
        current_user=current_user
    )


@router.post(
    "/orders/{order_id}/cancel/",
    status_code=status.HTTP_204_NO_CONTENT
)
async def cancel_order(
    order_id: int,
    db: database.AsyncSessionDep,
    order_service: services.OrderServiceDep,
    current_user: authentication.CurrentUserDep
) -> None:
    return await order_service.cancel_order(
        db=db,
        order_id=order_id,
        current_user=current_user
    )


@router.get(
    "/purchased-movies/",
    response_model=schemas.PurchasedMovieListResponseSchema
)
async def get_purchased_movie_list(
    order_service: services.OrderServiceDep,
    current_user: authentication.CurrentUserDep
) -> dict:
    return await order_service.get_purchased_movie_list(
        current_user=current_user
    )


@router.get("/payments/", response_model=schemas.PaymentListResponseSchema)
async def get_payment_list(
    db: database.AsyncSessionDep,
    query_params: schemas.PaymentListQuery,
    payment_service: services.PaymentServiceDep,
    current_user: authentication.CurrentModeratorOrAdminDep
) -> dict:
    return await payment_service.get_payment_list(
        db=db,
        query_params=query_params.model_dump()
    )


@router.get(
    "/payments/me/",
    response_model=schemas.CurrentUserPaymentListResponseSchema
)
async def get_current_user_payment_list(
    query_params: pagination.PaginationQuery,
    db: database.AsyncSessionDep,
    payment_service: services.PaymentServiceDep,
    current_user: authentication.CurrentUserDep
) -> dict:
    return await payment_service.get_current_user_payment_list(
        query_params=query_params.model_dump(),
        db=db,
        current_user=current_user
    )


@router.post(
    "/payments/me/clear/",
    status_code=status.HTTP_204_NO_CONTENT
)
async def clear_current_user_payment_list(
    db: database.AsyncSessionDep,
    payment_service: services.PaymentServiceDep,
    current_user: authentication.CurrentUserDep
) -> None:
    return await payment_service.clear_current_user_payment_list(
        db=db,
        current_user=current_user
    )


@router.get(
    "/payments/{payment_id}/",
    response_model=schemas.PaymentDetailResponseSchema
)
async def get_payment_detail(
    payment_id: int,
    db: database.AsyncSessionDep,
    payment_service: services.PaymentServiceDep,
    current_user: authentication.CurrentUserDep
) -> models.PaymentModel:
    return await payment_service.get_payment_detail(
        db=db,
        payment_id=payment_id,
        current_user=current_user
    )


@router.post(
    "/payments/",
    response_model=schemas.PaymentCreateResponseSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_payment(
    db: database.AsyncSessionDep,
    data: schemas.PaymentCreateRequestSchema,
    current_user: authentication.CurrentUserDep,
    payment_service: services.PaymentServiceDep,
    stripe_service: services.StripeServiceDep,
    s3_service: services.S3ServiceDep
) -> dict:
    return await payment_service.create_payment(
        db=db,
        data=data.model_dump(),
        current_user=current_user,
        stripe_service=stripe_service,
        s3_service=s3_service
    )


@router.get("/payment-success/")
async def payment_success() -> dict:
    return {"detail": "Payment successful!"}
