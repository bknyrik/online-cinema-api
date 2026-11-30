import stripe
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.settings import settings
from src.repositories import shopping as repositories
from src.database.models import shopping as models
from src.services.payment import StripeService


class StripeWebhookService:

    def __init__(self) -> None:
        self.order_repository = repositories.OrderRepository()
        self.payment_repository = repositories.PaymentRepository()

    async def handle_checkout_session_completed(
        self,
        db: AsyncSession,
        stripe_service: StripeService,
        event: stripe.Event,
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
        order = await self.order_repository.aget_by_id(
            db=db,
            id_=payment.order_id
        )
        order.status = "PAID"
        await db.commit()

    async def handle_events(
        self,
        db: AsyncSession,
        request: Request,
        stripe_service: StripeService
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

            if event.type == "checkout.session.completed":
                checkout_session = await stripe_service.retrieve_checkout_session(
                    event.data.object.id
                )
                payment = await self.payment_repository.aget_by(
                    db=db,
                    expressions=[
                        models.PaymentModel.external_payment_id == checkout_session.id
                    ]
                )
                order = await self.order_repository.aget_by_id(
                    db=db,
                    id_=payment.order_id
                )
                order.status = "PAID"
                await db.commit()

        except stripe.SignatureVerificationError as err:
            print(err)
