from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.models import Product


class MenuCallBack(CallbackData, prefix="menu"):
    level: int
    menu_name: str
    category: int | None = None
    # page: int = 1
    product_id: int | None = None
    additive_id: int | None = None
    cart_id: int | None = None


def get_user_main_btns(*, level: int, sizes: tuple[int] = (2,)):
    keyboard = InlineKeyboardBuilder()
    btns = {
        "Товары 🍕": "catalog",
        "Корзина 🛒": "cart",
        "О нас ℹ️": "about",
        "Оплата 💰": "payment",
        "Доставка ⛵": "shipping",
    }
    for text, menu_name in btns.items():
        if menu_name == 'catalog':
            keyboard.add(InlineKeyboardButton(text=text,
                    callback_data=MenuCallBack(level=level+1, menu_name=menu_name).pack()))
        elif menu_name == 'cart':
            keyboard.add(InlineKeyboardButton(text=text,
                    callback_data=MenuCallBack(level=3, menu_name=menu_name).pack()))
        else:
            keyboard.add(InlineKeyboardButton(text=text,
                    callback_data=MenuCallBack(level=level, menu_name=menu_name).pack()))
            
    return keyboard.adjust(*sizes).as_markup()


def get_user_catalog_btns(*, level: int, categories: list, sizes: tuple[int] = (2,)):
    keyboard = InlineKeyboardBuilder()

    keyboard.add(InlineKeyboardButton(text='Назад',
                callback_data=MenuCallBack(level=level-1, menu_name='main').pack()))
    keyboard.add(InlineKeyboardButton(text='Корзина 🛒',
                callback_data=MenuCallBack(level=3, menu_name='cart').pack()))
    
    for c in categories:
        keyboard.add(InlineKeyboardButton(text=c.name,
                callback_data=MenuCallBack(level=level+1, menu_name="category", category=c.id).pack()))

    return keyboard.adjust(*sizes).as_markup()

def get_products_btns(
    *,
    level: int,
    text_for_btns: list | tuple,
    sizes: tuple[int] = (1, 1)
):
    keyboard = InlineKeyboardBuilder()

    keyboard.add(InlineKeyboardButton(text='Назад',
                callback_data=MenuCallBack(level=level-1, menu_name='catalog').pack()))
    keyboard.add(InlineKeyboardButton(text='Корзина 🛒',
                callback_data=MenuCallBack(level=3, menu_name='cart').pack()))
    
    for item in text_for_btns:
        text=f"{item.name}{' '+item.size+' ' if item.size else ' '}{round(item.price, 2)}р"
        keyboard.add(InlineKeyboardButton(text=text,
                callback_data=MenuCallBack(level=level, menu_name='add_to_cart', product_id=item.id).pack()))

    keyboard.adjust(*sizes)

    return keyboard.as_markup()

def get_additives_btns(
    *,
    cart_id: int,
    level: int,
    text_for_btns: Product,
    sizes: tuple[int] = (1, 1)
):
    keyboard = InlineKeyboardBuilder()

    # keyboard.add(InlineKeyboardButton(text='Назад',
    #             callback_data=MenuCallBack(level=level-1, menu_name='catalog').pack()))
    # keyboard.add(InlineKeyboardButton(text='Корзина 🛒',
    #             callback_data=MenuCallBack(level=3, menu_name='cart').pack()))
    additives = text_for_btns.additive
    for item in additives:
        text=f"{item.name} {round(item.price, 2)}р" 
        keyboard.add(InlineKeyboardButton(text=text,
                callback_data=MenuCallBack(level=level, menu_name='add_to_cart_additive', product_id=text_for_btns.id, additive_id=item.id, cart_id=cart_id).pack()))

    keyboard.adjust(*sizes)

    return keyboard.as_markup()


def get_user_cart(
    *,
    level: int,
    # page: int | None,
    prods_list: list | tuple | None,
    sizes: tuple[int] = (3,)
):
    keyboard = InlineKeyboardBuilder()
    if prods_list:
        for item in prods_list:
            # text=f"<strong>{item.product.name}</strong>\n"
            if item.additive:
                text=f"{item.product.name} {item.product.size+' ' if item.product.size else ''}{item.additive.name} {round(item.product.price + item.additive.price, 2)}р"
            else:
                text=f"{item.product.name} {item.product.size+' ' if item.product.size else ''}{round(item.product.price, 2)}р"
            row = [
                # InlineKeyboardButton(text='-1',
                #     callback_data=MenuCallBack(level=level, menu_name='decrement', product_id=item.product_id, cart_id=item.id).pack()), # , page=page
                    # InlineKeyboardButton(text=text,
                    # callback_data=MenuCallBack(level=level, menu_name='full_prod_name', product_id=item.product_id, cart_id=item.id).pack()),
                    InlineKeyboardButton(text="❌ "+text,
                    callback_data=MenuCallBack(level=level, menu_name='delete', product_id=item.product_id, cart_id=item.id).pack())
                    # InlineKeyboardButton(text='+1',
                    # callback_data=MenuCallBack(level=level, menu_name='increment', product_id=item.product_id, cart_id=item.id).pack()) # , page=page
                    ]
            keyboard.row(*row)
        row2 = [
        InlineKeyboardButton(text='На главную 🏠',
                    callback_data=MenuCallBack(level=0, menu_name='main').pack()),
        InlineKeyboardButton(text='Заказать',
                    callback_data=MenuCallBack(level=0, menu_name='order').pack()),
        ]
        return keyboard.row(*row2).as_markup()
    else:
        keyboard.add(
            InlineKeyboardButton(text='На главную 🏠',
                    callback_data=MenuCallBack(level=0, menu_name='main').pack()))
        return keyboard.adjust(*sizes).as_markup()


def get_callback_btns(*, btns: dict[str, str], sizes: tuple[int] = (2,)):
    keyboard = InlineKeyboardBuilder()

    for text, data in btns.items():
        keyboard.add(InlineKeyboardButton(text=text, callback_data=data))

    return keyboard.adjust(*sizes).as_markup()
