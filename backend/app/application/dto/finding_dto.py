from pydantic import BaseModel, Field


class FindingResponse(BaseModel):
    id: str
    cloud_provider: str
    account_id: str
    severity: str
    title: str
    description: str
    source: str
    status: str
    metadata: dict = Field(default_factory=dict)
    created_at: str


class CreateFindingRequest(BaseModel):
    cloud_provider: str
    account_id: str
    severity: str
    title: str
    description: str
    source: str
    metadata: dict = Field(default_factory=dict)
