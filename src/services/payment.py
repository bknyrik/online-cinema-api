import stripe
from stripe.v2.core import EventNotification
from stripe.checkout import Session


class StripeService:

    def __init__(self, stripe_api_key: str) -> None:
        self.client = stripe.StripeClient(stripe_api_key)

    async def create_checkout_session(self, params: dict) -> Session:
        return await self.client.v1.checkout.sessions.create_async(
            params=params
        )

    async def retrieve_checkout_session(
        self,
        session: str,
        params: dict | None = None
    ) -> Session:
        return await self.client.v1.checkout.sessions.retrieve_async(
            session,
            params=params
        )

    async def retrieve_payment_intent(
        self,
        intent: str,
        params: dict | None = None
    ) -> stripe.PaymentIntent:
        return await self.client.v1.payment_intents.retrieve_async(
            intent=intent,
            params=params
        )

    async def parse_event_notification(
        self,
        raw: str | bytes | bytearray,
        sig_header: str,
        secret: str
    ) -> EventNotification:
        return self.client.parse_event_notification(
            raw=raw,
            sig_header=sig_header,
            secret=secret
        )

    def construct_event(
        self,
        payload: str | bytes | bytearray,
        sig_header: str,
        secret: str
    ) -> stripe.Event:
        return self.client.construct_event(payload, sig_header, secret)

    async def create_product(self, params: dict) -> stripe.Product:
        return await self.client.v1.products.create_async(
            params=params
        )

    async def create_price(self, params: dict) -> stripe.Price:
        return await self.client.v1.prices.create_async(
            params=params
        )

    async def update_product(self, id_: int, params: dict) -> stripe.Product:
        return await self.client.v1.products.update_async(
            id=id_,
            params=params
        )

    async def update_price(self, price: str, params: dict) -> stripe.Price:
        return await self.client.v1.prices.update_async(
            price=price,
            params=params
        )

    async def delete_product(self, id_: int, params: dict) -> stripe.Product:
        return await self.client.v1.products.delete_async(
            id=id_,
            params=params
        )
