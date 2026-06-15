from core.models.subscription_cycle import SubscriptionCycle
from django.utils import timezone
from core.models.subscription_notification_log import NotificationLog
from core.tasks import send_email_task
from celery import shared_task
import logging
logger = logging.getLogger(__name__)

def create_notification_if_needed(cycle, notification_type, remaining_days):

    subject = f"Your MES Subscription Expires in {remaining_days} Day(s)"
    company_name = cycle.company_subscription.tenant.company.name
    expiry_date = cycle.end_date.strftime("%Y-%m-%d")

    message = f"""
Dear {company_name},

Your subscription to MES will expire in {remaining_days} day(s) on {expiry_date}.

Please renew your subscription before the expiry date to avoid any interruption in service.

Thank you for being a valued customer.

Best Regards,
Performolabs
""".strip()

    notification_log, created = NotificationLog.objects.get_or_create(
        subscription_cycle=cycle,
        notification_type=notification_type,
        defaults={"message": message, "status": "PENDING"}
    )

    # Already successfully sent — don't resend
    if not created and notification_log.status == "SENT":
        return

    # Retry failed/pending notification
    if not created:
        notification_log.message = message
        notification_log.status = "PENDING"
        notification_log.save(update_fields=["message", "status"])
    print("email task called")
    result = send_email_task.del  ay(
    args=[
        notification_log.id,
        subject,
        message,
        [cycle.company_subscription.tenant.company.email]
        ],
        queue="celery"
    )
    logger.warning(f"EMAIL TASK ID: {result.id}")



def handle_expired_subscription(cycle):

    subscription = cycle.company_subscription
    company_name = subscription.tenant.company.name

    subject = "Your MES Subscription Has Expired"

    message = f"""
        Dear {company_name},

        Your MES subscription has expired.

        Please renew your subscription to continue using MES services.

        Thank you for being a valued customer.

        Best Regards,
        Performolabs
        """.strip()

    notification_log, created = NotificationLog.objects.get_or_create(
        subscription_cycle=cycle,
        notification_type="EXPIRED",
        defaults={"message": message, "status": "PENDING"}
    )

    if not created and notification_log.status == "SENT":
        return

    if not created:
        notification_log.message = message
        notification_log.status = "PENDING"
        notification_log.save(update_fields=["message", "status"])

    if subscription.is_active:
        subscription.is_active = False
        subscription.save(update_fields=["is_active"])

    if cycle.is_active:
        cycle.is_active = False
        cycle.save(update_fields=["is_active"])

    send_email_task.delay(
        notification_log.id,
        subject,
        message,
        [subscription.tenant.company.email]
    )


@shared_task
def check_subscription_statuses():

    today = timezone.now().date()
    cycles = SubscriptionCycle.objects.filter(is_active=True)

    for cycle in cycles:
        end_date = cycle.end_date.date()
        days_left = (end_date - today).days

        if days_left == 7:
            create_notification_if_needed(cycle, "REMINDER_7", 7)
        elif days_left == 3:
            create_notification_if_needed(cycle, "REMINDER_3", 3)
        elif days_left == 1:
            create_notification_if_needed(cycle, "REMINDER_1", 1)
        elif days_left <= 0:
            handle_expired_subscription(cycle)