from app.application.use_cases.create_finding import CreateFindingUseCase
from app.application.use_cases.list_findings import ListFindingsUseCase
from app.application.use_cases.summarize_risk import SummarizeRiskUseCase
from app.application.use_cases.trigger_scan import TriggerScanUseCase
from app.domain.services.risk_engine import RiskEngine
from app.infrastructure.repositories.mongo_finding_repository import MongoFindingRepository
from app.infrastructure.services.scanner_dispatcher import CeleryScannerDispatcher


def get_list_findings_use_case() -> ListFindingsUseCase:
    return ListFindingsUseCase(repository=MongoFindingRepository())


def get_create_finding_use_case() -> CreateFindingUseCase:
    return CreateFindingUseCase(repository=MongoFindingRepository())


def get_summarize_risk_use_case() -> SummarizeRiskUseCase:
    return SummarizeRiskUseCase(
        repository=MongoFindingRepository(),
        risk_engine=RiskEngine(),
    )


def get_trigger_scan_use_case() -> TriggerScanUseCase:
    return TriggerScanUseCase(scanner_service=CeleryScannerDispatcher())
