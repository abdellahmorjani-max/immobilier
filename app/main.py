import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Property, Simulation, User
from app.schemas import (
    PredictionInput,
    PredictionOut,
    SimulationInput,
    SimulationOut,
    Token,
    UserCreate,
    UserOut,
)
from app.services import MLService, calculate_investment_metrics


app = FastAPI(
    title="FastAPI Professional Project",
    version="0.1.0",
)

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
MODEL_PATH = os.getenv("MODEL_PATH")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is not set.")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

ml_service = MLService()
if MODEL_PATH:
    try:
        ml_service.load_model(MODEL_PATH)
    except FileNotFoundError:
        ml_service = MLService()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError as exc:
        raise credentials_exception from exc

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user


@app.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)) -> UserOut:
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        budget=user_data.budget,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    user = db.query(User).filter(User.email == form_data.username).first()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=access_token, token_type="bearer")


@app.post("/predict", response_model=PredictionOut)
def predict_price(
    data: PredictionInput,
    current_user: User = Depends(get_current_user),
) -> PredictionOut:
    if ml_service.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model is not loaded. Set MODEL_PATH to a valid .pkl file.",
        )

    estimated_price = ml_service.predict(data)
    return PredictionOut(estimated_price=estimated_price)


@app.post("/simulate", response_model=SimulationOut, status_code=status.HTTP_201_CREATED)
def simulate_investment(
    data: SimulationInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SimulationOut:
    property_obj = db.query(Property).filter(Property.id == data.property_id).first()
    if property_obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    metrics = calculate_investment_metrics(
        purchase_price=data.purchase_price,
        monthly_rent=data.monthly_rent,
        annual_charges=data.charges_annual,
        annual_taxes=data.property_tax,
    )

    simulation = Simulation(
        property_id=data.property_id,
        user_id=current_user.id,
        scenario_type=data.scenario_type,
        monthly_rent=data.monthly_rent,
        charges_annual=data.charges_annual,
        property_tax=data.property_tax,
        loan_interest_rate=data.loan_interest_rate,
        net_yield=metrics["net_yield"],
        cash_flow=metrics["monthly_cash_flow"],
    )
    db.add(simulation)
    db.commit()
    db.refresh(simulation)
    return simulation


@app.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return current_user


@app.get("/", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
