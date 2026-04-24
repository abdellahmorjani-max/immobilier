from typing import Optional

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    budget: Optional[float] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    budget: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class PropertyCreate(BaseModel):
    title: str
    address: str
    city: str
    surface: float
    nombre_piece: int
    property_type: str
    description: Optional[str] = None
    owner_id: int


class PropertyOut(BaseModel):
    id: int
    title: str
    address: str
    city: str
    surface: float
    nombre_piece: int
    property_type: str
    description: Optional[str] = None
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


class PredictionInput(BaseModel):
    surface: float
    ville: str
    chambres: int


class PredictionOut(BaseModel):
    estimated_price: float


class SimulationInput(BaseModel):
    property_id: int
    purchase_price: float
    monthly_rent: float
    charges_annual: float
    property_tax: float
    loan_interest_rate: float
    scenario_type: str


class SimulationOut(BaseModel):
    id: int
    property_id: int
    user_id: int
    scenario_type: str
    monthly_rent: float
    charges_annual: float
    property_tax: float
    loan_interest_rate: float
    net_yield: float
    cash_flow: float

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
