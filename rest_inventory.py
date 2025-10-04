# rest_inventory.py

# --------------------------
# Imports
# --------------------------
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, PositiveInt, condecimal
from typing import List
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# --------------------------
# Database setup (SQLAlchemy)
# --------------------------
# Use environment variable DATABASE_URL if available (for Docker Compose)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://inventory:inventory@localhost:5432/inventory"  # fallback for local testing
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# --------------------------
# SQLAlchemy Product model
# --------------------------
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

# Create table if not exists
Base.metadata.create_all(bind=engine)

# --------------------------
# Pydantic models for validation
# --------------------------
class ProductCreate(BaseModel):
    name: str = Field(..., example="Widget A")
    quantity: PositiveInt = Field(..., example=10)  # quantity > 0
    price: condecimal(gt=0) = Field(..., example=19.99)  # price > 0

class ProductUpdate(ProductCreate):
    pass

class ProductResponse(ProductCreate):
    id: int

# --------------------------
# FastAPI app
# --------------------------
app = FastAPI(
    title="Inventory REST API",
    description="A RESTful API to manage products",
    version="1.0.0"
)

# --------------------------
# CRUD Endpoints
# --------------------------

@app.post("/products", response_model=ProductResponse)
def create_product(product: ProductCreate):
    session = SessionLocal()
    try:
        db_product = Product(
            name=product.name,
            quantity=product.quantity,
            price=float(product.price)
        )
        session.add(db_product)
        session.commit()
        session.refresh(db_product)
        return db_product
    finally:
        session.close()

@app.get("/products", response_model=List[ProductResponse])
def get_products():
    session = SessionLocal()
    try:
        products = session.query(Product).all()
        return products
    finally:
        session.close()

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    session = SessionLocal()
    try:
        product = session.query(Product).filter_by(id=product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    finally:
        session.close()

@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, updated: ProductUpdate):
    session = SessionLocal()
    try:
        product = session.query(Product).filter_by(id=product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        product.name = updated.name
        product.quantity = updated.quantity
        product.price = float(updated.price)
        session.commit()
        session.refresh(product)
        return product
    finally:
        session.close()

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    session = SessionLocal()
    try:
        product = session.query(Product).filter_by(id=product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        session.delete(product)
        session.commit()
        return {"message": f"Product ID {product_id} deleted successfully."}
    finally:
        session.close()

# --------------------------
# Run server with:
# uvicorn rest_inventory:app --reload
# --------------------------
