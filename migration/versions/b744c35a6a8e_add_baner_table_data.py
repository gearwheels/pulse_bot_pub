"""Add baner table data

Revision ID: b744c35a6a8e
Revises: 53d8557a1fe1
Create Date: 2025-02-20 02:28:35.756334

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from sqlalchemy.orm import Session
from aiogram.utils.formatting import Bold, as_list, as_marked_section

from database.models import Banner


# revision identifiers, used by Alembic.
revision: str = 'b744c35a6a8e'
down_revision: Union[str, None] = '53d8557a1fe1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


values = [
            {
                "name" :"main",
                "description": "Добро пожаловать!"
            },

            {
                "name":"about",
                "description": "Кафе 'Пульс инвест'.\nРежим работы - с 9 до 18."
            },

            {
                "name": "payment",
                "description": as_marked_section(
                    Bold("Варианты оплаты:"),
                    "Картой в боте",
                    "При получении карта/кеш",
                    "В заведении",
                    marker="✅ ",
                ).as_html()
            },

            {
                "name":"shipping",
                "description": as_list(
                    as_marked_section(
                        Bold("Варианты получения заказа:"),
                        "С собой",
                        "Покушать у нас",
                        marker="✅ ",
                        )
                    ).as_html()
            },

            {
                "name":'catalog',
                "description": 'Категории:'
            },
            {
                "name":'cart',
                "description": 'В корзине ничего нет!'
            },
            {
                "name": 'last_order',
                "description": 'Вы еще не заказывали через нашего бота!'
            }
        ]

def upgrade() -> None:
    bind = op.get_bind()
    session = Session(bind=bind)
            
    try:
        new_instances = [Banner(**value) for value in values]
        session.add_all(new_instances)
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
        for val in values:
            stmt = sa.delete(Banner).filter_by(**val)
            session.execute(stmt)
            session.flush() 
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

