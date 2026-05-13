import boto3, uuid, os
from django.conf import settings

class SpacesService:
    def __init__(self):

        print("KEY:", settings.DO_SPACES_KEY)
        print("SECRET:", settings.DO_SPACES_SECRET[:4] if settings.DO_SPACES_SECRET else "MISSING")
        print("REGION:", settings.DO_SPACES_REGION)
        print("BUCKET:", settings.DO_SPACES_BUCKET)
        print("ENDPOINT:", settings.DO_SPACES_ENDPOINT)

        self.client = boto3.client(
            's3',
            region_name           = settings.DO_SPACES_REGION,
            endpoint_url          = settings.DO_SPACES_ENDPOINT,
            aws_access_key_id     = settings.DO_SPACES_KEY,
            aws_secret_access_key = settings.DO_SPACES_SECRET,
        )
        self.bucket = settings.DO_SPACES_BUCKET

    def upload_base64(self, base64_str: str, tenant_id: int, folder: str = 'images') -> dict:
        import base64 as b64lib
        # strip header  data:image/png;base64,...
        header, data = base64_str.split(',', 1)
        ext           = header.split('/')[1].split(';')[0]   # png / jpeg
        raw           = b64lib.b64decode(data)
        key           = f"tenant_{tenant_id}/{folder}/{uuid.uuid4().hex}.{ext}"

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