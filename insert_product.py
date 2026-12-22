from database import SessionLocal
from models import Product

# 1. Create a database session
db = SessionLocal()

try:
    #2. Create a Product Object
    new_product = Product(
        name = "MacBook Air",
        price = 999.99
    )

    #3. Add the object to the session
    db.add(new_product)

    #4. Commit the transaction
    db.commit()

    #5. Refresh the object with database-generated values
    db.refresh(new_product)

    print("Product inserted successfully")
    print(
        f"ID: {new_product.id},"
        f"name: {new_product.name},"
        f"price: {new_product.price}"
        )

except Exception as e:
    db.rollback()
    print("Error", e)

finally:
    db.close()
