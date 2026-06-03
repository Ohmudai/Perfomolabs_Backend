from celery import shared_task
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import os
import logging
from core.models import ExportJob
from core.services.tenant_backup_service import TenantBackupService
from apps.client_user.utils.spaces import SpacesService
import socket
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

        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)

        return False

    except Exception as e:
        logger.error(f"Unexpected error: {e}")

        if self.request.retries < self.max_retries:
            raise self.retry(exc=e)

        return False
    
@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def generate_tenant_backup(self, job_id):
    logger.info(f"EXPORT STARTED | job_id={job_id} | host={socket.gethostname()}")

    try:
        from core.models import ExportJob

        job_id = int(job_id)

        logger.info("Fetching job from DB")

        job = ExportJob.objects.get(id=job_id)

        logger.info(f"FOUND JOB: {job.id} | tenant={job.tenant_id}")

        job.status = "PROCESSING"
        job.save()

        sql = TenantBackupService.generate_backup(job.tenant_id)

        logger.info("Backup generated successfully")

        space = SpacesService()

        result = space.upload_file(
            content=sql,
            tenant_id=job.tenant_id,
            file_ext="sql"
        )

        job.status = "DONE"
        job.file_path = result["key"]
        job.save()

        logger.info("EXPORT COMPLETED")

    except ExportJob.DoesNotExist:
        logger.error(f"Job not found: {job_id}")

    except Exception as e:
        logger.exception(f"EXPORT FAILED: {str(e)}")

        if 'job' in locals():
            job.status = "FAILED"
            job.save()

        raise