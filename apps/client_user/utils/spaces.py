import boto3, uuid, os
from django.conf import settings
import os

class SpacesService:
    def __init__(self):
        self.client = boto3.client(
            's3',
            region_name           = settings.DO_SPACES_REGION,
            endpoint_url          = settings.DO_SPACES_ENDPOINT,
            aws_access_key_id     = str(settings.DO_SPACES_KEY).strip(),
            aws_secret_access_key = str(settings.DO_SPACES_SECRET).strip(),
            config=boto3.session.Config(
                signature_version='s3v4',
                s3={'addressing_style': 'path'}
            )
        )
        self.bucket = settings.DO_SPACES_BUCKET
        self.environment = os.getenv("ENVIRONMENT", "dev")

    def upload_base64(self, base64_str: str, tenant_id: int, folder: str = 'images') -> dict:
        import base64 as b64lib

        # strip header  data:image/png;base64,...
        header, data = base64_str.split(',', 1)
        ext          = header.split('/')[1].split(';')[0]   # png / jpeg
        raw          = b64lib.b64decode(data)

       
        # key = f"mes-files/tenant_{tenant_id}/images/{folder}/{uuid.uuid4().hex}.{ext}"
        key = ( f"mes-files/" f"{self.environment}/" f"tenant_{tenant_id}/" f"images/{folder}/" f"{uuid.uuid4().hex}.{ext}" )
        self.client.put_object(
            Bucket      = self.bucket,
            Key         = key,
            Body        = raw,
            ACL         = 'public-read',
            ContentType = f'image/{ext}',
        )

        url = f"{settings.DO_SPACES_CDN_URL}/{key}"
        return {'key': key, 'url': url}

    def delete(self, key: str) -> bool:
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
            return True
        except Exception:
            return False