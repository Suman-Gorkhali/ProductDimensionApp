from sqlalchemy import Integer, String, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from database import Base #Imported from database.py class Base(DeclarativeBase)

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        index = True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    price: Mapped[float] = mapped_column(
        Numeric(10,2),
        nullable = False
    )

