from src.repositories import shopping as repositories


class StripeWebhookService:

    def __init__(self) -> None:
        self.order_repository = repositories.OrderRepository()
        self.payment_repository = repositories.PaymentRepository()
