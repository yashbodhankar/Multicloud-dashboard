from fastapi import APIRouter

from app.api.v1.endpoints import auth, cloud_accounts, compliance, findings, reports, scans, users

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(cloud_accounts.router, prefix="/cloud-accounts", tags=["cloud accounts"])
api_router.include_router(compliance.router, prefix="/compliance", tags=["compliance"])
api_router.include_router(findings.router, prefix="/findings", tags=["findings"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(scans.router, prefix="/scans", tags=["scans"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
