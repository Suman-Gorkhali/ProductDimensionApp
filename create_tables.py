from database import engine, Base
import models

# Create tables that do not already exist
Base.metadata.create_all(bind=engine)

print("Database tables created successfully")