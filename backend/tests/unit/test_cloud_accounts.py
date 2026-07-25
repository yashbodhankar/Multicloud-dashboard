from app.api.v1.endpoints.cloud_accounts import _mask_access_key, _validation_status
from app.application.dto.cloud_account_dto import CloudAccountCreateRequest


def test_mask_access_key_preserves_only_edges():
    assert _mask_access_key("AKIA1234567890ABCD") == "AKIA****ABCD"
    assert _mask_access_key(None) is None


def test_validation_status_requires_supported_credential():
    ready_payload = CloudAccountCreateRequest(
        name="Prod",
        account_id="123456789012",
        access_key_id="AKIA1234567890ABCD",
        secret_access_key="secret",
    )
    incomplete_payload = CloudAccountCreateRequest(
        name="Prod",
        account_id="123456789012",
    )

    assert _validation_status(ready_payload) == "ready"
    assert _validation_status(incomplete_payload) == "needs_credentials"


def test_validation_status_accepts_gcp_project_or_api_key():
    gcp_payload = CloudAccountCreateRequest(
        name="GCP Prod",
        provider="gcp",
        account_id="billing-001",
        project_id="cloudshield-prod",
        auth_type="api_key",
        service_account_json='{"type":"service_account"}',
    )

    assert _validation_status(gcp_payload) == "ready"
