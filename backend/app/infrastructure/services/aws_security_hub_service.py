import boto3

from app.core.config import settings


class AWSSecurityHubService:
    def __init__(self) -> None:
        self.client = boto3.client(
            "securityhub",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )

    async def get_findings(self, max_results: int = 20) -> list[dict]:
        # Adapter stub: this can be moved to thread pool if high-volume API usage is required.
        response = self.client.get_findings(MaxResults=max_results)
        return response.get("Findings", [])
