import stripe
from fastapi import Request, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.settings import settings
from src.repositories import shopping as repositories
from src.repositories.notifications import NotificationRepository
from src.database.models import shopping as models
from src.database.models.accounts import UserModel
from src.services.payment import StripeService
from src.services.email_sender import EmailSenderService


class StripeWebhookService:

    def __init__(self) -> None:
        self.order_repository = repositories.OrderRepository()
        self.payment_repository = repositories.PaymentRepository()
        self.notification_repository = NotificationRepository()

    async def handle_checkout_session_async_payment_failed_or_expired(
        self,
        db: AsyncSession,
        current_user: UserModel,
        event: stripe.Event,
        stripe_service: StripeService
    ) -> None:
        checkout_session = await stripe_service.retrieve_checkout_session(
            event.data.object.id
        )

        payment = await self.payment_repository.aget_by(
            db=db,
            expressions=[
                models.PaymentModel.external_payment_id == checkout_session.id
            ]
        )

        await self.notification_repository.acreate(
            db=db,
            data={
                "user_id": payment.user_id,
                "text": "Try a different payment method"
            }
        )
        await db.commit()

    async def handle_checkout_session_completed(
        self,
        db: AsyncSession,
        stripe_service: StripeService,
        event: stripe.Event,
        email_sender_service: EmailSenderService,
        background_tasks: BackgroundTasks,
    ) -> None:
        checkout_session = await stripe_service.retrieve_checkout_session(
            event.data.object.id
        )

        if checkout_session.payment_status == "paid":
            payment_intent = await stripe_service.retrieve_payment_intent(
                checkout_session.payment_intent
            )

            payment = await self.payment_repository.aget_by(
                db=db,
                expressions=[
                    models.PaymentModel.external_payment_id
                    == checkout_session.id
                ]
            )
            order = await self.order_repository.aget_by_id(
                db=db,
                id_=int(checkout_session.metadata["order_id"]),
                load_relationships=[
                    joinedload(models.OrderModel.user),
                    joinedload(models.OrderModel.order_items)
                    .joinedload(models.OrderItemModel.movie)
                ]
            )
            movies = [order_item.movie for order_item in order.order_items]

            background_tasks.add_task(
                email_sender_service.send_successful_payment_email,
                order.user.email,
                settings.LINK_PURCHASED_MOVIE_LIST,
                movies
            )

            payment.external_payment_id = payment_intent.id
            order.status = "PAID"
            payment.status = "SUCCESSFUL"
            await db.commit()

    async def handle_events(
        self,
        db: AsyncSession,
        request: Request,
        background_tasks: BackgroundTasks,
        stripe_service: StripeService,
        email_sender_service: EmailSenderService,
        current_user: UserModel
    ) -> dict:
        endpoint_secret = settings.STRIPE_WEBHOOK_SECRET
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")

        try:
            event = stripe_service.construct_event(
                payload=payload,
                sig_header=sig_header,
                secret=endpoint_secret
            )

            if event.type in (
                "checkout.session.async_payment_failed",
                "checkout.session.expired"
            ):
                await self.handle_checkout_session_async_payment_failed_or_expired(
                    current_user=current_user,
                    db=db
                )

            if event.type == "checkout.session.completed":
                await self.handle_checkout_session_completed(
                    db=db,
                    event=event,
                    stripe_service=stripe_service,
                    email_sender_service=email_sender_service,
                    background_tasks=background_tasks
                )

            return {"success": True}
        except stripe.SignatureVerificationError as err:
            print(err)
            return {"success": False}
