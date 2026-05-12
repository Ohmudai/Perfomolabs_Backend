# tasks.py
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
import logging
import os
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    retry_backoff=True,
    retry_backoff_max=60,
)
def send_email_task(self, subject, message, recipient_list):
    if not recipient_list:
        logger.error(f"No recipient provided")
        return

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            recipient_list,
            fail_silently=False,
        )
        logger.info(f"Email sent successfully to {recipient_list}")
        return True

    except ConnectionRefusedError as exc:
        logger.error(f"Connection refused (attempt {self.request.retries + 1}): {exc}")
        
        if self.request.retries >= self.max_retries:
            logger.error(f"Email permanently failed after {self.max_retries} retries")
            return False
        
        raise self.retry(exc=exc)
        
    except Exception as exc:
        logger.error(f"Email failed (attempt {self.request.retries + 1}): {exc}")
        
        if self.request.retries >= self.max_retries:
            logger.error(f"Email permanently failed")
            return False
        
        raise self.retry(exc=exc)