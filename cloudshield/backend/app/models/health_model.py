from pydantic import BaseModel


class HealthModel(BaseModel):
    status: str
    checks: dict[str, bool]
