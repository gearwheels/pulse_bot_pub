from aiogram.utils.formatting import Bold, as_list, as_marked_section


categories = ['Еда', 'Напитки']

description_for_info_pages = {
    "main": "Добро пожаловать!",
    "about": "Кафе 'Пульс инвест'.\nРежим работы - с 9 до 18.",
    "payment": as_marked_section(
        Bold("Варианты оплаты:"),
        "Картой в боте",
        "При получении карта/кеш",
        "В заведении",
        marker="✅ ",
    ).as_html(),
    "shipping": as_list(
        as_marked_section(
            Bold("Варианты получения заказа:"),
            "С собой",
            "Покушать у нас",
            marker="✅ ",
        )
    ).as_html(),
    'catalog': 'Категории:',
    'cart': 'В корзине ничего нет!',
    'last_order': 'Вы еще не заказывали через нашего бота!'
}
