"""Add test data for table Additives Products Categores and ProdAdditives

Revision ID: 693f84103ce3
Revises: b744c35a6a8e
Create Date: 2025-02-20 02:29:36.923522

"""

from typing import Sequence, Union

from alembic import op
from sqlalchemy.orm import Session
import sqlalchemy as sa

from database.models import Product, Category, Additive, ProdAdditive


# revision identifiers, used by Alembic.
revision: str = '693f84103ce3'
down_revision: Union[str, None] = 'b744c35a6a8e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



categories = [
    {"name": 'Еда'}, 
    {"name": 'Напитки'}
]

products = [
    {
        "name": "Чай зеленый",
        "size": "M",
        "iiko_id": "8489a0c6-eb37-46ac-aa98-e1b945c04ea3",
        # "category_id": 2,
        "price": 150
    },
    {
        "name": "Капучино",
        "size": "М",
        "iiko_id": "7b89e2ec-3d9a-4b5f-8216-99481d1dfc26",
        # "category_id": 2,
        "price": 280
    }
]

additives = [
    {
        "name": "соевое M",
        "iiko_id":"5aed4096-b0c8-4ac5-a20b-4e627d8b58f5",
        "productGroupId_ikko":"2c3304c2-85fd-40a5-b035-804529275dfe",
        "price": 20
    }
]

def upgrade() -> None:
    bind = op.get_bind()
    session = Session(bind=bind)
            
    try:
        new_instances = [Category(**value) for value in categories]
        session.add_all(new_instances)

        query = sa.select(Category).filter_by(**categories[1]) # 1
        result = session.execute(query)
        categ = result.scalar_one_or_none()

        # new_instances = [Product(**) for value in products] # value.update({"category_id": categ.id})
        new_instances = []
        for value in products:
            value.update({"category_id": categ.id})
            new_instances.append(Product(**value))
        session.add_all(new_instances)

        new_instances = [Additive(**value) for value in additives]
        session.add_all(new_instances)

        session.commit()

        query = sa.select(Product).filter_by(**products[1]) # 1
        result = session.execute(query)
        prod = result.scalar_one_or_none()

        query = sa.select(Additive).filter_by(**additives[0])
        result = session.execute(query) 
        addit = result.scalar_one_or_none()

        session.add(ProdAdditive(product_id=prod.id,additive_id=addit.id))
        session.commit()

    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
      

def downgrade() -> None:
    # Удаление данных при откате миграции
    bind = op.get_bind()
    session = Session(bind=bind)
    try:
        query = sa.select(Product).filter_by(**products[1]) # 1
        result = session.execute(query)
        prod = result.scalar_one_or_none()

        query = sa.select(Additive).filter_by(**additives[0])
        result = session.execute(query)
        addit = result.scalar_one_or_none()

        query = sa.delete(ProdAdditive).filter_by(product_id=prod.id, additive_id=addit.id)
        session.execute(query)

        for val in additives:
            stmt = sa.delete(Additive).filter_by(**val)
            session.execute(stmt)
            session.flush()

        for val in products:
            stmt = sa.delete(Product).filter_by(**val)
            session.execute(stmt)

        for val in categories:
            stmt = sa.delete(Category).filter_by(**val)
            session.execute(stmt)

        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
