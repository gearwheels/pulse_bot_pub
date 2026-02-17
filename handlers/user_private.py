
import random
import sys
from aiogram import F, types, Router, Bot
from aiogram.filters import CommandStart
from pydantic import create_model, EmailStr


from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from dao.dao import UserDAO, ProductDAO, AdditiveDAO, CartDAO, OldOrderDAO, BannerDAO, CategoryDAO

from database.models import Additive, Cart, ProdAdditive, Product
from filters.chat_types import ChatTypeFilter
# from handlers.req_iiko import fetch1, fetch
from kbds.inline import MenuCallBack, get_products_btns, get_user_cart, get_user_catalog_btns, get_user_main_btns, get_additives_btns
from handlers.req_iiko import ApiClient


user_private_router = Router()
user_private_router.message.filter(ChatTypeFilter(["private"]))


@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message, session_without_commit: AsyncSession):
    FilterModel = create_model(
        'FilterModel',
        name=(str, ...)
    )
    banner = await BannerDAO.find_one_or_none(session=session_without_commit, filters=FilterModel(name="main"))
    reply_markup = get_user_main_btns(level=0)
    await message.answer(text=banner.description, reply_markup=reply_markup)


async def add_to_cart(callback: types.CallbackQuery, callback_data: MenuCallBack, session_with_commit: AsyncSession):
    from_user = callback.from_user
    FilterModel = create_model(
        'FilterModel',
        user_id=(int, ...)
    )
    ValueModel = create_model(
        'ValueModel',
        user_id=(int, ...),
        product_id=(int, ...),
        quantity=(int, ...)
    )
    user = await UserDAO.find_one_or_none(session=session_with_commit, filters=FilterModel(user_id=int(from_user.id)))
    if not user:
        values = create_model('ValuesModel', user_id=(int, ...), first_name=(str, ...))
        await UserDAO.add(session=session_with_commit, values=values(user_id=int(from_user.id), first_name=from_user.first_name)) # **user_data
    # await CartDAO.add_product(session=session_with_commit, prod_data={
    #     "user_id": from_user.id, 
    #     "product_id": callback_data.product_id
    # })
    cart_item = await CartDAO.add(session=session_with_commit, 
        values=ValueModel(user_id=from_user.id, product_id=callback_data.product_id, quantity=1)
    )
    # prod = await orm_get_product(session_with_commit, callback_data.product_id)
    prod = await ProductDAO.find_one_or_none_by_id(session=session_with_commit, data_id=callback_data.product_id)
    await callback.answer(f"Товар добавлен в корзину {prod.name} {prod.price}р.")
    
    return cart_item.id

async def add_additive_to_cart(callback: types.CallbackQuery, callback_data: MenuCallBack, session_with_commit: AsyncSession):

    ValueModel = create_model(
        'ValueModel',
        additive_id=(int, ...)
    )

    await CartDAO.update_one_by_id(
        session=session_with_commit, 
        data_id=callback_data.cart_id,
        values=ValueModel(additive_id=callback_data.additive_id)
    )


@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "order"))
async def order_complete(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_with_commit: AsyncSession):
    FilterModel = create_model(
        'FilterModel',
        user_id=(int, ...)
    )
    carts = await CartDAO.find_all(session=session_with_commit, filters=FilterModel(user_id=callback.from_user.id))
    total_price = round(
        sum(cart.quantity * cart.product.price for cart in carts), 2
    )
    random.seed(callback.from_user.id)
    num_order = random.randint(1,1000)
    text = f"Номер заказа: {num_order}\n"
    for cart_item in carts:
        if cart_item.additive:
            cart_price = round(cart_item.quantity * (cart_item.product.price + cart_item.additive.price), 2)
            text+=f"<strong>{cart_item.product.name} {cart_item.product.size} + {cart_item.additive.name}</strong>\n\t{cart_item.product.price} + {cart_item.additive.price}р  = {cart_price}руб\n" # x {cart_item.quantity}
        else:
            cart_price = round(cart_item.quantity * cart_item.product.price , 2)
            text+=f"<strong>{cart_item.product.name} </strong>\n\t{cart_item.product.price}р = {cart_price}руб\n" # x {cart_item.quantity}
        await CartDAO.delete_many(session_with_commit, FilterModel(user_id=callback.from_user.id))
    text+=f"Товаров в корзине {len(carts)}.\nОбщая стоимость товаров в корзине {total_price}"
    # for item in carts:
    #     cart_price = round(item.quantity * item.product.price, 2)
    #     text+=f"<strong>{item.product.name}</strong>\n\t{item.product.price}р x {item.quantity} = {cart_price}руб\n"
    #     await CartDAO.delete_many(session_with_commit, FilterModel(user_id=callback.from_user.id))
    # text+=f"Товаров в корзине {len(carts)}.\nОбщая стоимость товаров в корзине {total_price}"
    await bot.send_message(chat_id=-1002269051571, text=text)

    try:
        iiko_api = ApiClient("https://api-ru.iiko.services")

    except Exception as e:
        await bot.send_message(chat_id=bot.my_admins_list[0], text=f"ERROR: \n {e}")

    try:
        # response1 = await ApiClient.create_order(carts=carts) 
        response1 = await iiko_api.create_order(carts=carts, num_order=num_order) 
        print("_____________________________________")
        print("response ORDER ", response1)
        print("_____________________________________")
        await bot.send_message(chat_id=bot.my_admins_list[0], text=f"response1\n{response1}")
    except Exception as e:
        await bot.send_message(chat_id=bot.my_admins_list[0], text=f"ERROR: \n {e}")
        raise e
        # sys.exit(0)
    # await bot.send_message(chat_id=callback.from_user.id, text=text)
    await callback.message.edit_text(text=text, reply_markup=None)
    await callback.answer()

@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "add_to_cart")) 
async def add_to_cart_prod(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_with_commit: AsyncSession):
    cart_id = await add_to_cart(callback, callback_data, session_with_commit)
    query = select(Product).options(selectinload(Product.additive)).filter_by(**{"id": callback_data.product_id})
    print(f"{query}")
    res = await session_with_commit.execute(query)
    prod = res.scalar_one_or_none()
    
    if prod.additive:
        kb = get_additives_btns(level=callback_data.level,text_for_btns=prod, cart_id=cart_id)
        await callback.message.edit_text(text=f"Выберете модификаторы", reply_markup=kb)
    await callback.answer()
    

@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "add_to_cart_additive"))
async def add_to_cart_additive(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_with_commit: AsyncSession):
    await add_additive_to_cart(callback, callback_data, session_with_commit)
    await catalog(callback, callback_data, session_with_commit)
    await callback.answer()

# @user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "full_prod_name"))
# async def full_prod_name(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_without_commit: AsyncSession):
#     cart_item = await CartDAO.find_one_or_none_by_id(session=session_without_commit, data_id=callback_data.cart_id)
#     if cart_item.additive:
#         text=f"{cart_item.product.name} {cart_item.product.size} {cart_item.product.price}р + {cart_item.additive.name} {cart_item.additive.price}р"
#     else:
#         text=f"{cart_item.product.name} {cart_item.product.size} {cart_item.product.price}р"
#     await callback.answer(text=text, show_alert=True)
    

@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "delete"))
async def delete_cart_item(callback: types.CallbackQuery, callback_data: MenuCallBack, session_with_commit: AsyncSession):
    cart_item = await CartDAO.find_one_or_none_by_id(session=session_with_commit, data_id=callback_data.cart_id)
    if cart_item.additive:
        text=f"{cart_item.product.name} {cart_item.product.size} {cart_item.product.price}р + {cart_item.additive.name} {cart_item.additive.price}р"
    else:
        text=f"{cart_item.product.name} {cart_item.product.size} {cart_item.product.price}р"
    
    await CartDAO.delete_one_by_id(session=session_with_commit, data_id=callback_data.cart_id)
    await callback.answer(text="Удалено: "+text, show_alert=True)
    await carts(callback, callback_data, session_with_commit)
        


@user_private_router.callback_query(MenuCallBack.filter(F.level == 0))
async def main_menu(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_without_commit: AsyncSession):
    FilterModel = create_model(
        'FilterModel',
        name=(str, ...)
    )
    banner = await BannerDAO.find_one_or_none(session=session_without_commit, filters=FilterModel(name=callback_data.menu_name))
    kbds = get_user_main_btns(level=callback_data.level)
    await callback.answer()
    await callback.message.edit_text(text=banner.description, reply_markup=kbds)
    

@user_private_router.callback_query(MenuCallBack.filter(F.level == 1))
async def catalog(callback: types.CallbackQuery, callback_data: MenuCallBack, session_without_commit: AsyncSession):
    categories = await CategoryDAO.get_name(session=session_without_commit)
    kbds = get_user_catalog_btns(level=callback_data.level, categories=categories)
    await callback.answer()
    # return "New Catalog", kbds
    await callback.message.edit_text(text="New Catalog", reply_markup=kbds)
    

@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "category"))
async def products(callback: types.CallbackQuery, callback_data: MenuCallBack, bot: Bot, session_without_commit: AsyncSession):
    FilterModel = create_model(
        'FilterModel',
        category_id=(int, ...)
    )
    products = await ProductDAO.find_all(session=session_without_commit, filters=FilterModel(category_id=callback_data.category))
    category = await CategoryDAO.find_one_or_none_by_id(session=session_without_commit, data_id=callback_data.category)
    text=f"Каталог {category.name}"
    kbds = get_products_btns(
        level=callback_data.level,
        text_for_btns=products,
    )
    await callback.answer()
    await callback.message.edit_text(text=text, reply_markup=kbds)


@user_private_router.callback_query(MenuCallBack.filter(F.menu_name == "cart"))  # F.level == 3
async def carts(callback: types.CallbackQuery, callback_data: MenuCallBack, session_with_commit: AsyncSession):
    FilterModel = create_model(
        'FilterModel',
        user_id=(int, ...)
    )
    carts = await CartDAO.find_all(session=session_with_commit, filters=FilterModel(user_id=callback.from_user.id))
    # carts = await orm_get_user_carts(session_with_commit, callback.from_user.id) # callback.from_user.id
    # РАЗОБРАТЬСЯ 
    print(f"\n\n________\n{len(carts)}\n__________\n\n")
    if len(carts) == 0:
        text=f"<strong>ПУСТО!</strong>"
        kbds = get_user_cart(
            level=callback_data.level,
            # page=None,
            prods_list=None,
        )
    else:
        total_price = round(
            sum(cart.quantity * (cart.product.price + cart.additive.price) if cart.additive else cart.quantity * cart.product.price for cart in carts), 2
        )
        text = f""
        for cart_item in carts:
            if cart_item.additive:
                cart_price = round(cart_item.quantity * (cart_item.product.price + cart_item.additive.price), 2)
                text+=f"<strong>{cart_item.product.name} {cart_item.product.size} + {cart_item.additive.name}</strong>\n\t{cart_item.product.price} + {cart_item.additive.price}р  = {cart_price}руб\n" # x {cart_item.quantity}
            else:
                cart_price = round(cart_item.quantity * cart_item.product.price , 2)
                text+=f"<strong>{cart_item.product.name} </strong>\n\t{cart_item.product.price}р = {cart_price}руб\n" # x {cart_item.quantity}
        text+=f"Товаров в корзине {len(carts)}.\nОбщая стоимость товаров в корзине {total_price}"
        text+=f"\n\nУдалить по нажатию на кнопку:"
        kbds = get_user_cart(
            level=callback_data.level,
            # page=page,
            prods_list=carts,
        )
    await callback.answer()
    await callback.message.edit_text(text=text, reply_markup=kbds)
