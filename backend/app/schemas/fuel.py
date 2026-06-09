import uuid
from datetime import date

from pydantic import BaseModel, field_validator, model_validator


class FuelEntryCreate(BaseModel):
    entry_date: date
    liters: float
    cost_per_liter: float
    km_at_entry: int
    fuel_type: str = "diesel"
    station: str | None = None
    notes: str | None = None

    @field_validator("liters")
    @classmethod
    def liters_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Cantitatea de combustibil trebuie să fie pozitivă")
        return round(v, 2)

    @field_validator("cost_per_liter")
    @classmethod
    def cost_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Prețul pe litru trebuie să fie pozitiv")
        return round(v, 3)

    @field_validator("km_at_entry")
    @classmethod
    def km_positive(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Kilometrajul nu poate fi negativ")
        return v

    @property
    def total_cost(self) -> float:
        return round(self.liters * self.cost_per_liter, 2)


class FuelEntryUpdate(BaseModel):
    entry_date: date | None = None
    liters: float | None = None
    cost_per_liter: float | None = None
    km_at_entry: int | None = None
    fuel_type: str | None = None
    station: str | None = None
    notes: str | None = None

    @field_validator("liters")
    @classmethod
    def liters_positive(cls, v: float | None) -> float | None:
        if v is not None and v <= 0:
            raise ValueError("Cantitatea de combustibil trebuie să fie pozitivă")
        return v

    @field_validator("km_at_entry")
    @classmethod
    def km_positive(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("Kilometrajul nu poate fi negativ")
        return v


class FuelEntryResponse(BaseModel):
    id: uuid.UUID
    vehicle_id: uuid.UUID
    entry_date: date
    liters: float
    cost_per_liter: float
    total_cost: float
    km_at_entry: int
    fuel_type: str
    station: str | None
    notes: str | None
    consumption_per_100km: float | None

    model_config = {"from_attributes": True}


class FuelListResponse(BaseModel):
    items: list[FuelEntryResponse]
    total: int


class MonthlyStats(BaseModel):
    month: str       # "2026-05"
    total_liters: float
    total_cost: float
    avg_consumption: float | None


class FuelStatsResponse(BaseModel):
    total_entries: int
    total_liters: float
    total_cost: float
    avg_consumption_per_100km: float | None
    current_month_cost: float
    current_month_liters: float
    monthly: list[MonthlyStats]
