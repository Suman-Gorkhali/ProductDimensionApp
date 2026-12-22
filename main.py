from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal

from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import get_db
from models import Product


app = FastAPI()


## GET welcome message
@app.get("/")
def home():
    return {"message": "Welcome to Product API"}




## Response to GET, CREATE, REPLACE, UPDATE, DELETE: Product Pydantic Model
class ProductResponse(BaseModel):
    id: int
    name: str
    price: Decimal

    model_config = ConfigDict(from_attributes = True)


## GET products
@app.get("/products", response_model = list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    statement = select(Product)
    result = db.execute(statement)
    existing_products = result.scalars().all()
    return existing_products


## GET product by ID
@app.get("/products/{product_id}", response_model = ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    statement = select(Product).where(Product.id == product_id)
    result = db.execute(statement)
    existing_product = result.scalar_one_or_none()

    if existing_product is None:
        raise HTTPException(status_code = 404, detail = "Product not found")

    return existing_product



## Request to POST CREATE: Product Pydantic Model
class ProductCreate(BaseModel):
    model_config = ConfigDict(extra = "forbid") # It explicitly reject additional fields 
    
    name: str = Field(min_length=3)
    price: float = Field(gt=0)


## POST CREATE
@app.post("/products", response_model = ProductResponse, status_code = 201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        name = product.name,
        price = Decimal(str(product.price))
    )

    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        
        return new_product
    
    except Exception:
        db.rollback()
        raise HTTPException(status_code = 500, detail = "Could not create product")




## Request to PUT REPLACE: Product Pydantic Model
class ProductReplace(BaseModel):
    name: str = Field(min_length = 3, max_length = 300)
    price: Decimal = Field(gt=0)


## PUT REPLACE
@app.put("/products/{product_id}", response_model = ProductResponse)
def replace_product(product_id: int, product: ProductReplace, db: Session = Depends(get_db)):
    try:
        statement = select(Product).where(Product.id == product_id)
        result = db.execute(statement)
        
        existing_product = result.scalar_one_or_none()

        if existing_product is None:
            raise HTTPException(status_code = 404, detail = "Product not found")
        
        existing_product.name = product.name
        existing_product.price = product.price

        db.commit()
        db.refresh(existing_product)

        return existing_product

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code = 500, detail = "Could not replace product")




## Request to PATCH UPDATE: Product Pydantic Model
class ProductUpdate(BaseModel):
    name: str | None = Field(default = None, min_length = 3, max_length = 100)
    price: Decimal | None = Field(default = None, gt=0)


## PATCH UPDATE
@app.patch("/products/{product_id}", response_model = ProductResponse)
def update_product(product_id: int, product: ProductUpdate, db: Session = Depends(get_db)):
    try:
        statement = select(Product).where(Product.id == product_id)
        result = db.execute(statement)
        existing_product = result.scalar_one_or_none()

        if existing_product is None:
            raise HTTPException(status_code = 404, detail = " Product not found")

        update_data = product.model_dump(exclude_unset = True)

        if not update_data:
            raise HTTPException(status_code = 400, detail = "No fields provided for update")
        
        for field, value in update_data.items():
            setattr(existing_product, field, value)
        
        db.commit()
        db.refresh(existing_product)

        return existing_product
    
    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code = 500, detail = "Could not update product")




## Response to DELETE: Product Pydantic Model
class DeleteResponse(BaseModel):
    message: str
    id: int
    name: str


## POST DELETE
@app.delete("/products/{product_id}", response_model = DeleteResponse)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    try:
        statement = select(Product).where(Product.id == product_id)

        result = db.execute(statement)
        existing_product = result.scalar_one_or_none()

        if existing_product == None:
            raise HTTPException(status_code = 404, detail = "Product not found")
        
        db.delete(existing_product)
        db.commit()

        return{
            "message": "!!! Following product deleted successfull", 
            "id": existing_product.id, 
            "name": existing_product.name
            }

    except HTTPException:
        raise
    
    except Exception as e:
        db.rollback()
        print("DELETE ERROR:", repr(e))
        raise HTTPException(status_code = 500, detail = "Could not delete product")



    # ## POST CREATE 
# @app.post("/products", response_model = ProductResponse, status_code=201)
# def create_product(product: ProductCreate):

#     for existing_product in products:
#         if existing_product["id"] == product.id:
#             raise HTTPException(
#                 status_code = 409,
#                 detail = "Product ID already exists"
#             )
    
#     new_product = {
#         **product.model_dump(),
#         "created_at": datetime.now(),
#         "inventory_status": "Available"
#     }
#     products.append(new_product)

#     return {
#         "message": "Product created successfully",
#         "product": new_product
#     }
