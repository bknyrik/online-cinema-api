import stripe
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
        params: dict
    ) -> Session:
        return await self.client.v1.checkout.sessions.retrieve(
            session=session,
            params=params
        )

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
