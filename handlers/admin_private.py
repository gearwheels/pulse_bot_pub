from aiogram import F, Router, types
from aiogram.filters import Command, StateFilter, or_f
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from pydantic import create_model
from sqlalchemy.ext.asyncio import AsyncSession

from database.orm_query import (
    orm_delete_product,
    orm_get_product,
    orm_get_products,
    orm_update_product,
)
from dao.dao import UserDAO, ProductDAO, AdditiveDAO, CartDAO, OldOrderDAO, BannerDAO, CategoryDAO
from utils.fetch_menu_from_iiko import add_category_and_prdcts


from filters.chat_types import ChatTypeFilter, IsAdmin

from kbds.inline import get_callback_btns
from kbds.reply import get_keyboard


admin_router = Router()
admin_router.message.filter(ChatTypeFilter(["private"]), IsAdmin())


ADMIN_KB = get_keyboard(
    "Добавить товар",
    "Ассортимент",
    # "Добавить/Изменить баннер",
    placeholder="Выберите действие",
    sizes=(2,),
)


@admin_router.message(Command("admin"))
async def admin_features(message: types.Message):
    await message.answer("Что хотите сделать?", reply_markup=ADMIN_KB)

@admin_router.message(Command("fetch_menu"))
async def admin_features(message: types.Message, session_with_commit: AsyncSession):
    # await message.answer("Что хотите сделать?", reply_markup=ADMIN_KB)
    await message.answer(text="Обновление...")
    await add_category_and_prdcts(session_with_commit)
    await message.answer(text="Меню обновлено!")


@admin_router.message(F.text == 'Ассортимент')
async def admin_features(message: types.Message, session_without_commit: AsyncSession):
    categories = await CategoryDAO.get_name(session_without_commit)
    btns = {category.name : f'category_{category.id}' for category in categories}
    await message.answer("Выберите категорию", reply_markup=get_callback_btns(btns=btns))


@admin_router.callback_query(F.data.startswith('category_'))
async def starring_at_product(callback: types.CallbackQuery, session_without_commit: AsyncSession):
    category_id = callback.data.split('_')[-1]
    FilterModel = create_model(
        'FilterModel',
        category_id=(int, ...)
    )
    for product in await ProductDAO.find_all(session_without_commit, FilterModel(category_id=int(category_id))): # orm_get_products(session_without_commit, int(category_id))
        await callback.message.answer(
            # product.image,
            text=f"<strong>{product.name}\
                    </strong>\nСтоимость: {round(product.price, 2)}",
            reply_markup=get_callback_btns(
                btns={
                    "Удалить": f"delete_{product.id}",
                    "Изменить": f"change_{product.id}",
                },
                sizes=(2,)
            ),
        )
    await callback.answer()
    await callback.message.answer("ОК, вот список товаров ⏫")


@admin_router.callback_query(F.data.startswith("delete_"))
async def delete_product_callback(callback: types.CallbackQuery, session_with_commit: AsyncSession):
    product_id = callback.data.split("_")[-1]
    # await orm_delete_product(session_with_commit, int(product_id))
    await ProductDAO.delete_one_by_id(session=session_with_commit, data_id=int(product_id))

    await callback.answer("Товар удален")
    await callback.message.answer("Товар удален!")

  
######################### FSM для дабавления/изменения товаров админом ###################

class AddProduct(StatesGroup):
    # Шаги состояний
    name = State()
    size = State()
    iiko_id = State()
    category_id = State()
    price = State()
    # image = State()

    product_for_change = None

    texts = {
        "AddProduct:name": "Введите название заново:",
        "AddProduct:iiko_id": "Введите iiko_id заново:",
        "AddProduct:category_id": "Выберите категорию  заново ⬆️",
        "AddProduct:price": "Введите стоимость заново:",
        # "AddProduct:image": "Этот стейт последний, поэтому...",
    }


# Становимся в состояние ожидания ввода name
@admin_router.callback_query(StateFilter(None), F.data.startswith("change_"))
async def change_product_callback(
    callback: types.CallbackQuery, state: FSMContext, session_without_commit: AsyncSession
):
    product_id = callback.data.split("_")[-1]

    # product_for_change = await orm_get_product(session_without_commit, int(product_id))
    product_for_change = await ProductDAO.find_one_or_none_by_id(session=session_without_commit, data_id=int(product_id))

    AddProduct.product_for_change = product_for_change

    await callback.answer()
    await callback.message.answer(
        "Введите название товара", reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(AddProduct.name)


# Становимся в состояние ожидания ввода name
@admin_router.message(StateFilter(None), F.text == "Добавить товар")
async def add_product(message: types.Message, state: FSMContext):
    await message.answer(
        "Введите название товара", reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(AddProduct.name)


# Хендлер отмены и сброса состояния должен быть всегда именно здесь,
# после того, как только встали в состояние номер 1 (элементарная очередность фильтров)
@admin_router.message(StateFilter("*"), Command("отмена"))
@admin_router.message(StateFilter("*"), F.text.casefold() == "отмена")
async def cancel_handler(message: types.Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    if current_state is None:
        return
    if AddProduct.product_for_change:
        AddProduct.product_for_change = None
    await state.clear()
    await message.answer("Действия отменены", reply_markup=ADMIN_KB)


# Вернутся на шаг назад (на прошлое состояние)
@admin_router.message(StateFilter("*"), Command("назад"))
@admin_router.message(StateFilter("*"), F.text.casefold() == "назад")
async def back_step_handler(message: types.Message, state: FSMContext) -> None:
    current_state = await state.get_state()

    if current_state == AddProduct.name:
        await message.answer(
            'Предидущего шага нет, или введите название товара или напишите "отмена"'
        )
        return

    previous = None
    for step in AddProduct.__all_states__:
        if step.state == current_state:
            await state.set_state(previous)
            await message.answer(
                f"Ок, вы вернулись к прошлому шагу \n {AddProduct.texts[previous.state]}"
            )
            return
        previous = step


# Ловим данные для состояние name и потом меняем состояние на size
@admin_router.message(AddProduct.name, F.text)
async def add_name(message: types.Message, state: FSMContext):
    if message.text == "." and AddProduct.product_for_change:
        await state.update_data(name=AddProduct.product_for_change.name)
    else:
        # Здесь можно сделать какую либо дополнительную проверку
        # и выйти из хендлера не меняя состояние с отправкой соответствующего сообщения
        # например:
        if 3 >= len(message.text) >= 100:
            await message.answer(
                "Название товара не должно превышать 100 символов\n и быть не менее трех символов. \n Введите заново"
            )
            return

        await state.update_data(name=message.text)
    await message.answer("Введите size товара")
    await state.set_state(AddProduct.size)


# Ловим данные для состояние size и потом меняем состояние на iiko_id
@admin_router.message(AddProduct.size, F.text)
async def add_name(message: types.Message, state: FSMContext):
    if message.text == "." and AddProduct.product_for_change:
        await state.update_data(size=AddProduct.product_for_change.size)
    else:
        # Здесь можно сделать какую либо дополнительную проверку
        # и выйти из хендлера не меняя состояние с отправкой соответствующего сообщения
        # например:
        if 1 >= len(message.text) >= 3:
            await message.answer(
                "Название товара не должно превышать 3 символа\nи быть не менее одного символа. \n Введите заново"
            )
            return

        await state.update_data(size=message.text)
    await message.answer("Введите iiko_id товара")
    await state.set_state(AddProduct.iiko_id)

# Хендлер для отлова некорректных вводов для состояния name
@admin_router.message(AddProduct.name)
async def add_name2(message: types.Message, state: FSMContext):
    await message.answer("Вы ввели не допустимые данные, введите текст названия товара")


# Ловим данные для состояние iiko_id и потом меняем состояние на price
@admin_router.message(AddProduct.iiko_id, F.text)
async def add_iiko_id(message: types.Message, state: FSMContext, session_without_commit: AsyncSession):
    if message.text == "." and AddProduct.product_for_change:
        await state.update_data(iiko_id=AddProduct.product_for_change.iiko_id)
    else:
        if 4 >= len(message.text):
            await message.answer(
                "Слишком короткое iiko_id. \n Введите заново"
            )
            return
        await state.update_data(iiko_id=message.text)

    categories = await CategoryDAO.get_name(session_without_commit)
    btns = {category.name : str(category.id) for category in categories}
    await message.answer("Выберите категорию", reply_markup=get_callback_btns(btns=btns))
    await state.set_state(AddProduct.category_id)

# Хендлер для отлова некорректных вводов для состояния iiko_id
@admin_router.message(AddProduct.iiko_id)
async def add_description2(message: types.Message, state: FSMContext):
    await message.answer("Вы ввели не допустимые данные, введите текст описания товара")


# Ловим callback выбора категории
@admin_router.callback_query(AddProduct.category_id)
async def category_choice(callback: types.CallbackQuery, state: FSMContext , session_without_commit: AsyncSession):
    if int(callback.data) in [category.id for category in await CategoryDAO.get_name(session_without_commit)]: 
        await callback.answer()
        await state.update_data(category_id=int  (callback.data))
        await callback.message.answer('Теперь введите цену товара.')
        await state.set_state(AddProduct.price)
    else:
        await callback.message.answer('Выберите катеорию из кнопок.')
        await callback.answer()

#Ловим любые некорректные действия, кроме нажатия на кнопку выбора категории
@admin_router.message(AddProduct.category_id)
async def category_choice2(message: types.Message, state: FSMContext):
    await message.answer("'Выберите катеорию из кнопок.'") 


# Ловим данные для состояние price и потом меняем состояние на image
@admin_router.message(AddProduct.price, F.text)
async def add_price(message: types.Message, state: FSMContext, session_with_commit: AsyncSession):
    if message.text == "." and AddProduct.product_for_change:
        await state.update_data(price=AddProduct.product_for_change.price)
    else:
        try:
            price = float(message.text)
        except ValueError:
            await message.answer("Введите корректное значение цены")
            return

        await state.update_data(price=price)
        data = await state.get_data()
        print(f"\n________________\n{data}\n________________\n")
    try:
        if AddProduct.product_for_change:
            # await orm_update_product(session_with_commit, AddProduct.product_for_change.id, data)
            ValueModel = create_model(
                'ValueModel',
                name=(str, ...),
                size=(str, ...),
                iiko_id=(str, ...),
                category_id=(int, ...),
                price=(float, ...)
            )
            await ProductDAO.update_one_by_id(session_with_commit, AddProduct.product_for_change.id, ValueModel(**data)) 
        else:
            await ProductDAO.add_product(session_with_commit, data)
        await message.answer("Товар добавлен/изменен", reply_markup=ADMIN_KB)
        await state.clear()

    except Exception as e:
        await message.answer(
            f"Ошибка: \n{str(e)}\nОбратись к программеру, он опять денег хочет",
            reply_markup=ADMIN_KB,
        )
        await state.clear()
        raise e
    AddProduct.product_for_change = None
    

# Хендлер для отлова некорректных ввода для состояния price
@admin_router.message(AddProduct.price)
async def add_price2(message: types.Message, state: FSMContext):
    await message.answer("Вы ввели не допустимые данные, введите стоимость товара")

