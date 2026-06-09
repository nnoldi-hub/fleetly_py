import uuid
from datetime import date, timedelta

from pydantic import BaseModel, EmailStr, field_validator

from app.models.driver import LicenseCategory

LICENSE_EXPIRY_WARNING_DAYS = 30


class DriverCreate(BaseModel):
    full_name: str
    email: EmailStr | None = None
    phone: str | None = None
    cnp: str | None = None
    license_number: str | None = None
    license_category: LicenseCategory | None = None
    license_expiry: date | None = None
    assigned_vehicle_id: uuid.UUID | None = None

    @field_validator("full_name")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Numele nu poate fi gol")
        return v.strip()

    @field_validator("cnp")
    @classmethod
    def cnp_valid(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            if len(v) != 13 or not v.isdigit():
                raise ValueError("CNP-ul trebuie să aibă exact 13 cifre")
        return v


class DriverUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    cnp: str | None = None
    license_number: str | None = None
    license_category: LicenseCategory | None = None
    license_expiry: date | None = None
    assigned_vehicle_id: uuid.UUID | None = None

    @field_validator("full_name")
    @classmethod
    def not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Numele nu poate fi gol")
        return v.strip() if v else v

    @field_validator("cnp")
    @classmethod
    def cnp_valid(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            if v and (len(v) != 13 or not v.isdigit()):
                raise ValueError("CNP-ul trebuie să aibă exact 13 cifre")
        return v


class LicenseStatus(str):
    pass


class DriverResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    full_name: str
    email: str | None
    phone: str | None
    license_number: str | None
    license_category: LicenseCategory | None
    license_expiry: date | None
    assigned_vehicle_id: uuid.UUID | None
    license_status: str  # "ok" | "expiring_soon" | "expired"

    model_config = {"from_attributes": True}

    @classmethod
    def from_driver(cls, driver: object) -> "DriverResponse":
        today = date.today()
        expiry = getattr(driver, "license_expiry", None)

        if expiry is None:
            license_status = "ok"
        elif expiry < today:
            license_status = "expired"
        elif expiry <= today + timedelta(days=LICENSE_EXPIRY_WARNING_DAYS):
            license_status = "expiring_soon"
        else:
            license_status = "ok"

        return cls(
            id=driver.id,  # type: ignore[attr-defined]
            company_id=driver.company_id,  # type: ignore[attr-defined]
            full_name=driver.full_name,  # type: ignore[attr-defined]
            email=driver.email,  # type: ignore[attr-defined]
            phone=driver.phone,  # type: ignore[attr-defined]
            license_number=driver.license_number,  # type: ignore[attr-defined]
            license_category=driver.license_category,  # type: ignore[attr-defined]
            license_expiry=driver.license_expiry,  # type: ignore[attr-defined]
            assigned_vehicle_id=driver.assigned_vehicle_id,  # type: ignore[attr-defined]
            license_status=license_status,
        )


class DriverListResponse(BaseModel):
    items: list[DriverResponse]
    total: int
    page: int
    page_size: int
    pages: int
