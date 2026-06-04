import boto3
import uuid
import os
import io
import logging
from datetime import datetime
from django.conf import settings

logger = logging.getLogger(__name__)

class SpacesService:
    def __init__(self):
        self.client = boto3.client(
            's3',
            region_name           = settings.DO_SPACES_REGION,
            endpoint_url          = settings.DO_SPACES_ENDPOINT,
            aws_access_key_id     = str(settings.DO_SPACES_KEY).strip(),
            aws_secret_access_key = str(settings.DO_SPACES_SECRET).strip(),
            config=boto3.session.Config(
                signature_version='s3v4'
            )
        )
        self.bucket = settings.DO_SPACES_BUCKET
        self.environment = os.getenv("ENVIRONMENT", "dev")

    def upload_base64(self, base64_str: str, tenant_id: int, folder: str = 'images') -> dict:
        import base64 as b64lib

        header, data = base64_str.split(',', 1)
        ext          = header.split('/')[1].split(';')[0]
        raw          = b64lib.b64decode(data)

        key = ( f"mes-files/{self.environment}/tenant_{tenant_id}/images/{folder}/{uuid.uuid4().hex}.{ext}" )
        
        self.client.put_object(
            Bucket      = self.bucket,
            Key         = key,
            Body        = raw,
            ACL         = 'public-read',
            ContentType = f'image/{ext}',
        )

        url = f"{settings.DO_SPACES_CDN_URL}/{key}"
        return {'key': key, 'url': url}

    def upload_file(self, content: str, tenant_id: int, file_ext: str = "sql", folder: str = "backup"):
        file_name = (
            f"{folder}_{datetime.now().strftime('%Y%m%d%H%M%S')}_"
            f"{uuid.uuid4().hex}.{file_ext}"
        )

        key = (
            f"mes-files/company-db-manual-backups/"
            f"{self.environment}/"
            f"tenant_{tenant_id}/"
            f"{folder}/"
            f"{file_name}"
        )

        content_type_map = {
            "sql": "application/sql",
            "txt": "text/plain",
            "json": "application/json",
        }
        content_type = content_type_map.get(file_ext, "application/octet-stream")
        encoded_content = content.encode("utf-8")
        
        try:
            self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=encoded_content,
                ACL="private",
                ContentType=content_type
            )
            url = self.get_signed_url(key)
            return {"key": key, "url": url}
            
        except Exception as e:
            logger.error(f"Failed uploading backup file to Spaces: {str(e)}")
            raise

    def delete(self, key: str) -> bool:
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
            return True
        except Exception as e:
            logger.error(f"Failed deleting object {key} from Spaces: {str(e)}")
            return False
        
    def get_signed_url(self, key: str, expires: int = 3600):
        try:
            return self.client.generate_presigned_url(
                ClientMethod="get_object",
                Params={
                    "Bucket": self.bucket,
                    "Key": key
                },
                ExpiresIn=expires
            )
        except Exception as e:
            logger.error(f"Failed generating presigned URL for {key}: {str(e)}")
            raise
