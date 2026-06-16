import os
import logging
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
from celery import shared_task


from core.models.subscription_notification_log import NotificationLog

logger = logging.getLogger(__name__)

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name="core.tasks.send_email_task"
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
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)
        return False
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)
        return False




@shared_task(bind=True, max_retries=3, default_retry_delay=30, name="core.tasks.send_subs_notification_email_task")
def send_subs_notification_email_task(self, notification_log_id, subject, message, recipient_list):
    logger.info("🔥 send_email_task ENTERED")
    logger.info(f"Recipients: {recipient_list}")
    logger.info(f"Subject: {subject}")
    logger.info(f"Message: {message}")
    # logger.info(f"Sender: {os.getenv("DEFAULT_EMAIL_USER")}")
    if not recipient_list:
        logger.error("No recipients provided")
        _mark_failed(notification_log_id)
        return False

    api_key = os.getenv("BREVO_API_KEY")
    if not api_key:
        logger.error("BREVO_API_KEY missing")
        _mark_failed(notification_log_id)
        return False

    try:
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = api_key

        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )

        email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": recipient} for recipient in recipient_list],
            sender={"email": os.getenv("DEFAULT_EMAIL_USER")},
            subject=subject,
            text_content=message
        )

        api_instance.send_transac_email(email)
        logger.info(f"Email sent to {recipient_list}")

        NotificationLog.objects.filter(id=notification_log_id).update(status="SENT")
        return True

    except ApiException as e:
        logger.error(f"Brevo API error: {e}")
        return _handle_failure(self, notification_log_id, e)

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return _handle_failure(self, notification_log_id, e)

def _handle_failure(task, notification_log_id, exc):
    if task.request.retries < task.max_retries:
        # leave status as PENDING -- Celery will retry, no final state yet
        raise task.retry(exc=exc)
    _mark_failed(notification_log_id)
    return False


def _mark_failed(notification_log_id):
    NotificationLog.objects.filter(id=notification_log_id).update(status="FAILED")


@shared_task(
    bind=True, 
    max_retries=3, 
    default_retry_delay=30
)
def generate_tenant_backup(self, job_id):
    from core.models import ExportJob
    from core.services.tenant_backup_service import TenantBackupService
    from apps.client_user.utils.spaces import SpacesService

    logger.info(f"EXPORT STARTED | job_id={job_id}")
    job = None
    
    try:
        job = ExportJob.objects.get(id=job_id)
        job.status = "PROCESSING"
        job.save()
        
        logger.info(f"Processing tenant backup | tenant={job.tenant_id}")
        sql = TenantBackupService.generate_backup(job.tenant_id)
        logger.info("Backup generated successfully")
        
        space = SpacesService()
        result = space.upload_file(
            content=sql,
            tenant_id=job.tenant_id,
            file_ext="sql"
        )
        
        file_url = None
        if isinstance(result, dict):
            file_url = result.get("url")
            if not file_url and result.get("key"):
                file_url = f"{os.getenv('DO_SPACES_CDN_URL')}/{result['key']}"
                
        if not file_url:
            raise ValueError("Failed to retrieve a valid file path or URL from Storage Service")

        job.status = "DONE"
        job.file_path = file_url
        job.save()
        logger.info(f"EXPORT COMPLETED | job_id={job_id}")
        return True

    except ExportJob.DoesNotExist as e:
        logger.error(f"ExportJob not found | job_id={job_id}")
        return False

    except Exception as e:
        logger.exception(f"EXPORT FAILED | job_id={job_id} | error={str(e)}")
        
        if job:
            try:
                if self.request.retries >= self.max_retries:
                    job.status = "FAILED"
                    job.save()
            except Exception as db_err:
                logger.error(f"Could not update ExportJob status to FAILED: {db_err}")
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)
        
        return False
