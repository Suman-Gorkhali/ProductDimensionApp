from database import SessionLocal
from models import Product
from sqlalchemy import select

db = SessionLocal()

try:
    statement = select(Product)
    result = db.execute(statement)

    products = result.scalars().all()

    for product in products:
        print(
            f"ID: {product.id}, \n"
            f"Name: {product.name}, \n"
            f"Price: {product.price}"
        )
    
finally:
    db.close()