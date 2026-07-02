import httpx

from app.core.config import settings


class ZapService:
    async def quick_scan(self, target_url: str) -> dict:
        # Simplified call placeholder for ZAP API integration.
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{settings.zap_base_url}/JSON/core/view/version/"
            )
        return {
            "zap_status_code": response.status_code,
            "zap_version": response.json().get("version"),
            "target": target_url,
        }
