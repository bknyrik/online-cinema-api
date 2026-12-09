from fastapi import APIRouter, Request, BackgroundTasks

from src.dependencies import database, services, authentication


router = APIRouter()


@router.post("/stripe-webhook/")
async def stripe_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: database.AsyncSessionDep,
    stripe_service: services.StripeServiceDep,
    webhook_service: services.StripeWebhookServiceDep,
    email_sender_service: services.EmailSenderServiceDep,
    current_user: authentication.CurrentUserDep
) -> dict:
    return await webhook_service.handle_events(
        db=db,
        request=request,
        stripe_service=stripe_service,
        email_sender_service=email_sender_service,
        background_tasks=background_tasks,
        current_user=current_user
    )
