import boto3

from app.core.config import settings


class S3ScannerService:
    def __init__(self) -> None:
        self.client = boto3.client(
            "s3",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )

    async def scan_bucket(self, bucket_name: str) -> dict:
        acl = self.client.get_bucket_acl(Bucket=bucket_name)
        return {
            "bucket": bucket_name,
            "grants": acl.get("Grants", []),
            "owner": acl.get("Owner", {}),
        }
