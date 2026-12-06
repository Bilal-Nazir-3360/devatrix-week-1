import datetime
from pydantic import BaseModel, field_validator


class Receipt(BaseModel):
    merchant: str | None = None
    date: datetime.date | None = None
    total: float | None = None
    currency: str | None = None

    @field_validator("total")
    @classmethod
    def total_must_not_be_negative(cls, v):
        if v is not None and v < 0:
            raise ValueError("total must not be negative")
        return v

    @field_validator("currency")
    @classmethod
    def currency_is_iso_code(cls, v):
        if v is None:
            return v
        v = v.strip().upper()
        if len(v) != 3 or not v.isalpha():
            raise ValueError("currency must be a 3-letter code like PKR")
        return v
