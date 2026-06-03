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
    
@shared_task(max_retries=3, default_retry_delay=30)
# def generate_tenant_backup(job_id):
#     logger.info(f"EXPORT TASK STARTED: {job_id}")
#     print("JOB ID RECEIVED:", job_id)
#     print("TYPE:", type(job_id))
#     job = ExportJob.objects.get(id=job_id)
#     print("TOTAL JOBS:", ExportJob.objects.count())
#     try:
#         job.status = "PROCESSING"
#         job.save()

#         logger.info(f"Generating backup for tenant {job.tenant_id}")

#         sql = TenantBackupService.generate_backup(job.tenant_id)

#         logger.info(f"Generated SQL length: {len(sql)}")

#         space = SpacesService()

#         result = space.upload_file(
#             content=sql,
#             tenant_id=job.tenant_id,
#             file_ext="sql"
#         )

#         logger.info(f"Uploaded file: {result}")

#         job.status = "DONE"
#         job.file_path = result["key"]
#         job.save()

#     except Exception as e:
#         logger.exception("EXPORT FAILED")

#         job.status = "FAILED"
#         job.save()

#         raise

def generate_tenant_backup(job_id):
    print("=" * 50)
    print("HOST:", socket.gethostname())
    print("JOB ID:", job_id)

    from core.models import ExportJob

    print("JOB COUNT:", ExportJob.objects.count())

    job = ExportJob.objects.get(id=job_id)

    print("FOUND JOB:", job.id)