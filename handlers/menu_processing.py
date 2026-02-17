from aiogram.types import InputMediaPhoto
from sqlalchemy.ext.asyncio import AsyncSession

from database.orm_query import (
    orm_add_to_cart,
    orm_delete_from_cart,
    # orm_get_banner,
    orm_get_categories,
    orm_get_products,
    orm_get_user_carts,
    orm_reduce_product_in_cart,
)
from kbds.inline import (
    get_products_btns,
    get_user_cart,
    get_user_catalog_btns,
    get_user_main_btns,
)

# from utils.paginator import Paginator


async def main_menu(session, level, menu_name):
    # TO DO переделать функцию вывода текста вместо банера 
    # banner = await orm_get_banner(session, menu_name)
    # image = InputMediaPhoto(media=banner.image, caption=banner.description)

    kbds = get_user_main_btns(level=level)

    return "Welcome!", kbds # "Welcome!"  banner.description


async def catalog(session, level, menu_name):
    # banner = await orm_get_banner(session, menu_name)
    # image = InputMediaPhoto(media=banner.image, caption=banner.description)

    categories = await orm_get_categories(session)
    kbds = get_user_catalog_btns(level=level, categories=categories)

    return "Catalog", kbds


# def pages(paginator: Paginator):
#     btns = dict()
#     if paginator.has_previous():
#         btns["◀ Пред."] = "previous"

#     if paginator.has_next():
#         btns["След. ▶"] = "next"

#     return btns


async def products(session, level, category):
    products = await orm_get_products(session, category_id=category)

    text=f"Каталог еды/напитков"

    kbds = get_products_btns(
        level=level,
        text_for_btns=products,
    )

    return text, kbds


# async def carts(session, level, menu_name, page, user_id, product_id):
#     if menu_name == "delete":
#         await orm_delete_from_cart(session, user_id, product_id)
#         if page > 1:
#             page -= 1
#     elif menu_name == "decrement":
#         is_cart = await orm_reduce_product_in_cart(session, user_id, product_id)
#         if page > 1 and not is_cart:
#             page -= 1
#     elif menu_name == "increment":
#         await orm_add_to_cart(session, user_id, product_id)

#     carts = await orm_get_user_carts(session, user_id)

#     if not carts:
#         # banner = await orm_get_banner(session, "cart")
#         # image = InputMediaPhoto(
#         #     media=banner.image, caption=f"<strong>{banner.description}</strong>"
#         # )

#         text=f"<strong>ПУСТО!</strong>"

#         kbds = get_user_cart(
#             level=level,
#             page=None,
#             prods_list=None,
#         )

#     else:
#         # paginator = Paginator(carts, page=page)

#         # cart = paginator.get_page()[0]

#         # cart_price = round(cart.quantity * cart.product.price, 2)
#         total_price = round(
#             sum(cart.quantity * cart.product.price for cart in carts), 2
#         )
#         text = f""
#         for item in carts:
#             cart_price = round(item.quantity * item.product.price, 2)
#             text+=f"<strong>{item.product.name}</strong>\n\t{item.product.price}$ x {item.quantity} = {cart_price}руб\n"
#         text+=f"Товаров в корзине {len(carts)}.\nОбщая стоимость товаров в корзине {total_price}"

#         # pagination_btns = pages(paginator)

#         kbds = get_user_cart(
#             level=level,
#             page=page,
#             # pagination_btns=pagination_btns,
#             prods_list=carts,
#         )

#     return text, kbds


async def get_menu_content(
    session: AsyncSession,
    level: int,
    menu_name: str,
    category: int | None = None,
    page: int | None = None,
    product_id: int | None = None,
    user_id: int | None = None,
):
    if level == 0:
        return await main_menu(session, level, menu_name)
    elif level == 1:
        return await catalog(session, level, menu_name)
    elif level == 2:
        return await products(session, level, category, page)
    # elif level == 3:
        # return await carts(session, level, menu_name, page, user_id, product_id)
