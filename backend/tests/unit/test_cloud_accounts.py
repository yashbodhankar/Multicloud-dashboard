import pytest
from pydantic import ValidationError

from app.api.v1.endpoints.cloud_accounts import _mask_access_key, _validation_status
from app.application.dto.cloud_account_dto import CloudAccountCreateRequest

VALID_AWS_SECRET = "abcdEFGH1234abcdEFGH1234abcdEFGH1234WXYZ"


def service_account_json(project_id: str = "cloudshield-prod") -> str:
    return (
        "{"
        '"type":"service_account",'
        f'"project_id":"{project_id}",'
        '"private_key":"-----BEGIN PRIVATE KEY-----\\nkey\\n-----END PRIVATE KEY-----\\n",'
        '"client_email":"cloudshield@cloudshield-prod.iam.gserviceaccount.com",'
        '"token_uri":"https://oauth2.googleapis.com/token"'
        "}"
    )


def test_mask_access_key_preserves_only_edges():
    assert _mask_access_key("AKIA1234567890ABCD") == "AKIA****ABCD"
    assert _mask_access_key(None) is None


def test_validation_status_requires_supported_credential():
    ready_payload = CloudAccountCreateRequest(
        name="Prod",
        account_id="123456789012",
        access_key_id="AKIA1234567890ABCDEF",
        secret_access_key=VALID_AWS_SECRET,
    )

    assert _validation_status(ready_payload) == "ready"


def test_aws_access_key_credentials_are_format_validated():
    with pytest.raises(ValidationError, match="AWS access key ID"):
        CloudAccountCreateRequest(
            name="Prod",
            account_id="123456789012",
            access_key_id="bad-key",
            secret_access_key=VALID_AWS_SECRET,
        )

    with pytest.raises(ValidationError, match="AWS secret access key"):
        CloudAccountCreateRequest(
            name="Prod",
            account_id="123456789012",
            access_key_id="AKIA1234567890ABCDEF",
            secret_access_key="secret",
        )


def test_aws_role_credentials_require_valid_role_arn():
    with pytest.raises(ValidationError, match="AWS role ARN"):
        CloudAccountCreateRequest(
            name="Prod",
            account_id="123456789012",
            auth_type="role",
            role_arn="not-an-arn",
        )


def test_validation_status_accepts_gcp_service_account_json():
    gcp_payload = CloudAccountCreateRequest(
        name="GCP Prod",
        provider="gcp",
        account_id="cloudshield-prod",
        project_id="cloudshield-prod",
        auth_type="service_account",
        service_account_json=service_account_json(),
    )

    assert _validation_status(gcp_payload) == "ready"


def test_gcp_legacy_api_key_auth_type_normalizes_when_service_account_json_is_present():
    gcp_payload = CloudAccountCreateRequest(
        name="GCP Prod",
        provider="gcp",
        account_id="cloudshield-prod",
        project_id="cloudshield-prod",
        auth_type="api_key",
        service_account_json=service_account_json(),
    )

    assert gcp_payload.auth_type == "service_account"
    assert _validation_status(gcp_payload) == "ready"


def test_gcp_api_key_alone_is_not_enough_for_inventory():
    with pytest.raises(ValidationError, match="service account JSON key"):
        CloudAccountCreateRequest(
            name="GCP Prod",
            provider="gcp",
            account_id="cloudshield-prod",
            project_id="cloudshield-prod",
            auth_type="api_key",
            api_key="AIza1234567890abcdefghijklmnopqrstuvwxy",
        )


def test_gcp_service_account_project_must_match_selected_project():
    with pytest.raises(ValidationError, match="must match"):
        CloudAccountCreateRequest(
            name="GCP Prod",
            provider="gcp",
            account_id="cloudshield-prod",
            project_id="cloudshield-prod",
            auth_type="service_account",
            service_account_json=service_account_json("other-project"),
        )
