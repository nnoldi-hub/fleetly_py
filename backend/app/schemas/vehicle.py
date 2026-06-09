import uuid
from datetime import date

from pydantic import BaseModel, field_validator

from app.models.vehicle import FuelType, VehicleStatus


class VehicleCreate(BaseModel):
    plate_number: str
    vin: str | None = None
    make: str
    model: str
    year: int
    color: str | None = None
    fuel_type: FuelType = FuelType.DIESEL
    status: VehicleStatus = VehicleStatus.ACTIVE
    current_km: int = 0
    purchase_date: date | None = None
    purchase_price: float | None = None

    @field_validator("plate_number")
    @classmethod
    def plate_not_blank(cls, v: str) -> str:
        v = v.strip().upper()
        if not v:
            raise ValueError("Numărul de înmatriculare nu poate fi gol")
        return v

    @field_validator("year")
    @classmethod
    def year_valid(cls, v: int) -> int:
        import datetime
        current_year = datetime.date.today().year
        if v < 1900 or v > current_year + 1:
            raise ValueError(f"Anul trebuie să fie între 1900 și {current_year + 1}")
        return v

    @field_validator("current_km")
    @classmethod
    def km_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Kilometrajul nu poate fi negativ")
        return v

    @field_validator("make", "model")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Câmpul nu poate fi gol")
        return v.strip()


class VehicleUpdate(BaseModel):
    plate_number: str | None = None
    vin: str | None = None
    make: str | None = None
    model: str | None = None
    year: int | None = None
    color: str | None = None
    fuel_type: FuelType | None = None
    status: VehicleStatus | None = None
    current_km: int | None = None
    purchase_date: date | None = None
    purchase_price: float | None = None

    @field_validator("plate_number")
    @classmethod
    def plate_not_blank(cls, v: str | None) -> str | None:
        if v is not None:
            return v.strip().upper() or None
        return v

    @field_validator("year")
    @classmethod
    def year_valid(cls, v: int | None) -> int | None:
        if v is not None:
            import datetime
            current_year = datetime.date.today().year
            if v < 1900 or v > current_year + 1:
                raise ValueError(f"Anul trebuie să fie între 1900 și {current_year + 1}")
        return v

    @field_validator("current_km")
    @classmethod
    def km_non_negative(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("Kilometrajul nu poate fi negativ")
        return v


class VehicleResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    plate_number: str
    vin: str | None
    make: str
    model: str
    year: int
    color: str | None
    fuel_type: FuelType
    status: VehicleStatus
    current_km: int
    purchase_date: date | None
    purchase_price: float | None

    model_config = {"from_attributes": True}


class VehicleListResponse(BaseModel):
    items: list[VehicleResponse]
    total: int
    page: int
    page_size: int
    pages: int
