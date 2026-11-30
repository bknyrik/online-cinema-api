from fastapi import APIRouter, Request

from src.dependencies import database, services


router = APIRouter()


@router.post("/stripe-webhook/")
async def stripe_webhook(
    request: Request,
    db: database.AsyncSessionDep,
    stripe_service: services.StripeServiceDep,
    webhook_service: services.StripeWebhookServiceDep
) -> dict:
    return await webhook_service.handle_events(
        db=db,
        request=request,
        stripe_service=stripe_service
    )
