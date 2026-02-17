from pydantic import BaseModel, create_model
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from dao.base import BaseDAO
from database.models import User, Banner, Category, Additive, Product, Cart, OldOrder


class UserDAO(BaseDAO[User]):
    model = User

    @classmethod
    async def update_username_age_by_id(cls, session: AsyncSession, data_id: int, username: str, age: int):
        user = await session.get(cls.model, data_id)
        user.username = username
        # user.profile.age = age
        await session.flush()

    @classmethod
    async def add_user(cls, session: AsyncSession, user_data: dict) -> User:
        """
        Добавляет пользователя и привязанный к нему профиль.

        Аргументы:
        - session: AsyncSession - асинхронная сессия базы данных
        - user_data: dict - словарь с данными пользователя и профиля

        Возвращает:
        - User - объект пользователя
        """
        # Создаем пользователя из переданных данных
        user = cls.model(
            user_id=user_data['user_id'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            phone=user_data['phone']
        )
        session.add(user)
        # Один коммит для обеих операций
        await session.commit()

        return user  # Возвращаем объект пользователя

    @classmethod
    async def get_all_users(cls, session: AsyncSession):
        # Создаем запрос для выборки всех пользователей
        query = select(cls.model)

        # Выполняем запрос и получаем результат
        result = await session.execute(query)

        # Извлекаем записи как объекты модели
        records = result.scalars().all()

        # Возвращаем список всех пользователей
        return records

    @classmethod
    async def get_user_id(cls, session: AsyncSession):
        # Создаем запрос для выборки id и username всех пользователей
        query = select(cls.model.id, cls.model.user_id)  # Указываем конкретные колонки
        print(query)  # Выводим запрос для отладки
        result = await session.execute(query)  # Выполняем асинхронный запрос
        records = result.all()  # Получаем все результаты
        return records  # Возвращаем список записей

class BannerDAO(BaseDAO[Banner]):
    model = Banner

class CategoryDAO(BaseDAO[Category]):
    model = Category

    @classmethod
    async def add_category(cls, session: AsyncSession, category_data: dict) -> Category:
        # Создаем пользователя из переданных данных
        category = cls.model(
            name=category_data['name']
        )
        session.add(category)
        # Один коммит для обеих операций
        await session.commit()
        return category  # Возвращаем объект пользователя
    
    @classmethod
    async def get_name(cls, session: AsyncSession):
        # Создаем запрос для выборки id и username всех пользователей
        query = select(cls.model.id, cls.model.name)  # Указываем конкретные колонки
        print(query)  # Выводим запрос для отладки
        result = await session.execute(query)  # Выполняем асинхронный запрос
        records = result.all()  # Получаем все результаты
        return records  # Возвращаем список записей

class AdditiveDAO(BaseDAO[Additive]):
    model = Additive
    
    @classmethod
    async def add_additive(cls, session: AsyncSession, user_data: dict) -> Additive:
        # Создаем пользователя из переданных данных
        user = cls.model(
            ikko_id=user_data['ikko_id'],
            name=user_data['name'],
            product_id=user_data['product_id'],
            price=user_data['price']
        )
        session.add(user)
        # Один коммит для обеих операций
        await session.commit()

        return user  # Возвращаем объект пользователя

class ProductDAO(BaseDAO[Product]):
    model = Product

    @classmethod
    async def add_product(cls, session: AsyncSession, product_data: dict) -> Product:
        # Создаем пользователя из переданных данных
        product = cls.model(**product_data)
        session.add(product)
        # Один коммит для обеих операций
        await session.flush()

        return product  # Возвращаем объект пользователя

class CartDAO(BaseDAO[Cart]):
    model = Cart

    @classmethod
    async def add_product(cls, session: AsyncSession, prod_data: dict) -> Cart:
        # Создаем позицию в корзине
        FilterModel = create_model(
            'FilterModel',
            user_id=(int, ...),
            product_id=(int, ...)
            )
        prod_in_cart = await CartDAO.find_one_or_none(session=session, filters=FilterModel(user_id=int(prod_data["user_id"]), product_id=int(prod_data["product_id"])))
        if prod_in_cart:
            prod_in_cart.quantity += 1
            await session.commit()
            return prod_in_cart
        else:
            prod = cls.model(
                user_id=prod_data["user_id"],
                product_id=prod_data["product_id"],
                quantity=1
                # additives=prod_data['additives']
            )
            session.add(prod)
            await session.flush()
            return prod  # Возвращаем объект позиции в заказе
        
    @classmethod
    async def reduce_del_product_in_cart(cls, session: AsyncSession, filters: BaseModel):
        carts = await cls.find_all(session, filters)
        cart = carts[0]
        if not cart:
            raise SQLAlchemyError(f"Error: reduce or delete prod {filters.model_dump()} but this prod {filters.model_dump()} not found")
        if cart.quantity > 1:
            cart.quantity -= 1
            await session.flush()
            return True
        else:
            await session.delete(cart)
            await session.flush()
            return False

class OldOrderDAO(BaseDAO[OldOrder]):
    model = OldOrder

    # @classmethod
    # async def add_old_order(cls, session: AsyncSession, user_data: dict) -> OldOrder:
    #     # Создаем пользователя из переданных данных
    #     user = cls.model(
    #         user_id=user_data['user_id'],
    #         product_id=user_data['product_id'],
    #         quantity=user_data['quantity'],
    #         additives=user_data['additives']
    #     )
    #     session.add(user)
    #     # Один коммит для обеих операций
    #     await session.commit()

    #     return user  # Возвращаем объект пользователя
