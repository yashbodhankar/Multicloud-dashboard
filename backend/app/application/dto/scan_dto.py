from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TriggerScanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    scan_type: Literal["aws_security_hub", "gcp_security", "s3", "trufflehog", "zap"]
    target: str = Field(min_length=1, max_length=512)


class TriggerScanResponse(BaseModel):
    task_id: str
    message: str
