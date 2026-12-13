from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SymptomLogCreate(BaseModel):
    """What the client must send to create a symptom log."""

    # Strip leading/trailing spaces, so "   " becomes "" and fails min_length.
    model_config = ConfigDict(str_strip_whitespace=True)

    patient_id: int = Field(gt=0)
    description: str = Field(min_length=1, max_length=500)
    severity: int = Field(ge=1, le=10)


class SymptomLogRead(BaseModel):
    """What the API sends back for a stored symptom log."""

    # Lets Pydantic read values from a database object, not just a dict.
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    description: str
    severity: int
    timestamp: datetime


class SymptomCreateResponse(BaseModel):
    message: str
    entry: SymptomLogRead