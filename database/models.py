import typing
from sqlalchemy import JSON, DateTime, ForeignKey, Numeric, String, Text, BigInteger, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, class_mapper
from sqlalchemy.ext.asyncio import AsyncAttrs
from typing import Any, Dict





class Base(DeclarativeBase): # AsyncAttrs, 
    __abstract__ = True  # Класс абстрактный, чтобы не создавать отдельную таблицу для него
    type_annotation_map = {
        dict[str, Any]: JSON
    }
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created: Mapped[DateTime] = mapped_column(DateTime, default=func.now())
    updated: Mapped[DateTime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # @declared_attr.directive
    # def __tablename__(cls) -> str:
    #     return cls.__name__.lower() + 's'

    def to_dict(self) -> dict:
        """Универсальный метод для конвертации объекта SQLAlchemy в словарь"""
        # Получаем маппер для текущей модели
        columns = class_mapper(self.__class__).columns
        # Возвращаем словарь всех колонок и их значений
        return {column.key: getattr(self, column.key) for column in columns}


class Banner(Base):
    __tablename__ = 'banner'

    name: Mapped[str] = mapped_column(String(15), unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)


class Category(Base):
    __tablename__ = 'category'

    name: Mapped[str] = mapped_column(String(150), nullable=False)

    # Связь один-ко-многим с Product
    product: Mapped[list["Product"]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan"
    )


class ProdAdditive(Base):
    __tablename__ = 'prod_additive'

    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'), nullable=False, ) # ondelete='CASCADE'
    additive_id: Mapped[int] = mapped_column(ForeignKey('additive.id'), nullable=False)

class Additive(Base): 
    __tablename__ = 'additive'

    iiko_id: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    # product_id: Mapped[int] = mapped_column(ForeignKey('product.id'), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(8,2), nullable=False)
    productGroupId_ikko: Mapped[str] = mapped_column(String(80), nullable=True)

    product: Mapped[list["Product"]] = relationship(
        "Product",
        secondary="prod_additive",
        back_populates="additive",
        cascade="all"
    )
    cart: Mapped[list["Cart"]] = relationship(
        back_populates="additive",
        cascade="all, delete-orphan"
    )
    old_order: Mapped[list["OldOrder"]] = relationship(
        back_populates="additive",
        cascade="all, delete-orphan"
    )

    
class Product(Base):
    __tablename__ = "product"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    iiko_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    price: Mapped[float] = mapped_column(Numeric(8,2), nullable=False)
    # image: Mapped[str] = mapped_column(String(150))
    size: Mapped[str] = mapped_column(String(3), nullable=True)
    category_id: Mapped[int] = mapped_column(ForeignKey('category.id'), nullable=False)

    # Связь многие-к-одному с User
    category: Mapped["Category"] = relationship(
        "Category",
        back_populates="product"
    )
    additive: Mapped[list["Additive"]] = relationship(
        "Additive",
        secondary="prod_additive",
        back_populates="product",
        cascade="all"
    )

    cart: Mapped[list["Cart"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan"
    )

    old_order: Mapped[list["OldOrder"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan"
    )


class User(Base):
    __tablename__ = 'user'

    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    first_name: Mapped[str] = mapped_column(String(150), nullable=True)
    last_name: Mapped[str] = mapped_column(String(150), nullable=True)
    phone: Mapped[str] = mapped_column(String(13), nullable=True)

    # Связь один-ко-многим с Cart   OldOrder
    cart: Mapped[list["Cart"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    old_order: Mapped[list["OldOrder"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )


class Cart(Base):
    __tablename__ = 'cart'

    user_id: Mapped[int] = mapped_column(ForeignKey('user.user_id'), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'), nullable=False)
    quantity: Mapped[int]
    additive_id: Mapped[int] = mapped_column(ForeignKey('additive.id'),nullable=True)

    user: Mapped["User"] = relationship(
        "User",
        back_populates="c  art"
    )

    # Связь один-ко-многим с Product
    product: Mapped["Product"] = relationship(
        "Product",
        back_populates="cart",
        lazy="joined"
    )
    additive: Mapped["Additive"] = relationship(
        "Additive",
        back_populates="cart",
        lazy="joined"
    )

class OldOrder(Base):
    __tablename__ = 'old_order'

    user_id: Mapped[int] = mapped_column(ForeignKey('user.user_id'), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'), nullable=False)
    quantity: Mapped[int]
    additive_id: Mapped[int] = mapped_column(ForeignKey('additive.id'),nullable=True)

    # Связь многие-к-одному с User
    user: Mapped["User"] = relationship(
        "User",
        back_populates="old_order"
    )

    # Связь один-ко-многим с Product
    product: Mapped["Product"] = relationship(
        "Product",
        back_populates="old_order"
    )

    additive: Mapped["Additive"] = relationship(
        "Additive",
        back_populates="old_order",
        lazy="joined"
    )

