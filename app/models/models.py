from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    budget = Column(Float, nullable=True)

    properties = relationship("Property", back_populates="owner", cascade="all, delete-orphan")
    simulations = relationship("Simulation", back_populates="user", cascade="all, delete-orphan")


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    address = Column(String, nullable=False)
    city = Column(String, nullable=False)
    surface = Column(Float, nullable=False)
    nombre_piece = Column(Integer, nullable=False)
    property_type = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="properties")
    estimations = relationship("Estimation", back_populates="property", cascade="all, delete-orphan")
    simulations = relationship("Simulation", back_populates="property", cascade="all, delete-orphan")


class Estimation(Base):
    __tablename__ = "estimations"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False)
    estimated_price = Column(Float, nullable=False)
    price_per_sqm = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)

    property = relationship("Property", back_populates="estimations")


class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    scenario_type = Column(String, nullable=False)
    monthly_rent = Column(Float, nullable=False)
    charges_annual = Column(Float, nullable=False)
    property_tax = Column(Float, nullable=False)
    loan_interest_rate = Column(Float, nullable=False)
    net_yield = Column(Float, nullable=False)
    cash_flow = Column(Float, nullable=False)

    property = relationship("Property", back_populates="simulations")
    user = relationship("User", back_populates="simulations")
