from pydantic import BaseModel


class AddressCreate(BaseModel):
    label: str = "Home"
    full_name: str
    phone: str
    line1: str
    city: str
    postal_code: str
    instructions: str | None = None
    is_default: bool = False


class AddressOut(AddressCreate):
    id: int

    class Config:
        from_attributes = True
