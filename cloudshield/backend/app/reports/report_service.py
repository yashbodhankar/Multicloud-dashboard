class ReportService:
    async def generate_report_metadata(self) -> dict[str, str]:
        return {"status": "report scaffolding ready"}
