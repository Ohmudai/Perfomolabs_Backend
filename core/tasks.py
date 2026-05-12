from celery import shared_task
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import os
import logging

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30
)
def send_email_task(self, subject, message, recipient_list):

    if not recipient_list:
        logger.error("No recipients provided")
        return False

    api_key = os.getenv("BREVO_API_KEY")
    if not api_key:
        logger.error("BREVO_API_KEY missing")
        return False

    try:
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = api_key

        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )

        email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": email} for email in recipient_list],
            sender={"email": os.getenv("DEFAULT_FROM_EMAIL")},
            subject=subject,
            text_content=message
        )

        api_instance.send_transac_email(email)

        logger.info(f"Email sent to {recipient_list}")
        return True

    except ApiException as e:
        logger.error(f"Brevo API error: {e}")

        # retry on API failure
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)

        return False

    except Exception as e:
        logger.error(f"Unexpected error: {e}")

        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)

        return False