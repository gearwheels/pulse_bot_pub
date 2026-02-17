from pydantic import BaseModel, create_model
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from dao.base import BaseDAO
from database.models import User, Banner, Category, Additive, Product, Cart, OldOrder, ProdAdditive
from sqlalchemy import delete, select
from handlers.req_iiko import ApiClient

iiko_api = ApiClient("https://api-ru.iiko.services")

async def delete_all_data_from_table(table, session_with_commit: AsyncSession):
    # await session_with_commit.query(table).delete()
    await session_with_commit.execute(delete(table))


async def add_category_and_prdcts(session_with_commit: AsyncSession):# -> Category:  , menu_dict: dict , product_id_on_front: set
        await delete_all_data_from_table(Cart, session_with_commit)
        await delete_all_data_from_table(ProdAdditive, session_with_commit)
        await delete_all_data_from_table(Product, session_with_commit)
        await delete_all_data_from_table(Additive, session_with_commit)
        await delete_all_data_from_table(Category, session_with_commit)
        
        menu_dict = await iiko_api.get_menu()
        for prods_category in menu_dict["productCategories"]:
    # ТАБЛИЦА CAT

    # ДОБАВЛЯЕМ В БД КАТЕГОРИЮ
            category=Category(
                name=prods_category['name']
                )
            session_with_commit.add(category)
            await session_with_commit.flush() #чтоб получить айди категории на след. шаге
        
                
            for product in  [token for token in menu_dict["products"] if token['productCategoryId']==prods_category['id']]:
                if product['isDeleted']:
                    continue

                if product['name'].split()[-1]=='М' or product['name'].split()[-1]=='M' or product['name'].split()[-1]=='L' or product['name'].split()[-1]=='S':

                    # ДОБАВЛЯЕМ В БД ПРОДУКТ С РАЗМЕРОМ
                    stmn = select(Product).filter_by(**{"iiko_id":product['id']})
                    result = await session_with_commit.execute(stmn)
                    product_input = result.scalar_one_or_none()

                    if not product_input:
                        product_input = Product(
                        category_id=category.id,
                        name=' '.join(product['name'].split()[0:-1]), # имя без размера
                        size=product['name'].split()[-1], # размер
                        iiko_id=product['id'], #id продукта iiko
                        price=round(float(product['sizePrices'][0]['price']['currentPrice']), 2), #цена
                        # category_id_iiko=category['id'], # id категории iiko
                        # prod_flg=int(product['id']in product_id_on_front) # флаг продукта на витрине
                        )
                        # print(f"product_input:{product_input.to_dict()}")
                        session_with_commit.add(product_input)
                    # Один коммит для обеих операций
                        await session_with_commit.flush()
                        
                else:
                    # ДОБАВЛЯЕМ В БД ПРОДУКТ БЕЗ РАЗМЕРА
                    #вместо цлс моледел - Продакт
                    stmn = select(Product).filter_by(**{"iiko_id":product['id']})
                    result = await session_with_commit.execute(stmn)
                    product_input = result.scalar_one_or_none()

                    if not product_input:
                        product_input = Product(
                        category_id=category.id,
                        name=product['name'], # имя без размера, конструкция отличается от блюд с размером
                        #,size=product['name'].split()[-1] # актульно для блюд с размером, они добавлены в if
                        iiko_id=product['id'], #id продукта iiko
                        price=round(float(product['sizePrices'][0]['price']['currentPrice']), 2), #цена
                        size=None
                        # ,category_id_iiko=category['id'] # id категории iiko, в нашем случае резерв для метча, если cat_id не заполнился
                        # ,prod_flg=int(product['id'] in product_id_on_front) # флаг продукта на витрине
                        )
                        session_with_commit.add(product_input) 
                        # Один коммит для обеих операций
                        await session_with_commit.flush()

        
                #ТАБЛИЦА aditives
        
                if len(product['groupModifiers'])>0:
                    for additive_iter in product['groupModifiers'][0]['childModifiers']:
                        stmn = select(Additive).filter_by(**{"iiko_id":additive_iter['id']})

                        result = await session_with_commit.execute(stmn)
                        aditive = result.scalar_one_or_none()
                        # print(stmn)
                        # print(additive_iter)
                        # print("aditive.name !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                        # print(aditive.name)

                        if not aditive:
                            # ДОБАВЛЯЕМ В БД КАТЕГОРИЮ
                            aditive=Additive(
                            # тут есть странные конструкции - почему то в ответе апи есть дубли, отличаются они только по полю parentGroup, которое мы в запросах не используем
                            price=[token['sizePrices'][0]['price']['currentPrice'] for token in menu_dict["products"] if token['id']==additive_iter['id']][0], # цена добавки !!!!!!!!! в меню ее нет поэтому забил руками
                            # ,ikko_prod_id=product['id'] # id продукта iiko, в нашем случае резерв для метча, если prod_id не заполнился
                            iiko_id=additive_iter['id'],
                            name=[token['name'] for token in menu_dict["products"] if token['id']==additive_iter['id']][0], #айди модификации айко + костыль, убираем дубли
                            productGroupId_ikko=[token['groupId'] for token in menu_dict["products"] if token['id']==additive_iter['id']][0] #айди группы, необходим для заказа в iiko + костыль, убираем дубли
                            )
                            session_with_commit.add(aditive)
                            await session_with_commit.flush()

                        relation_prod_addit = ProdAdditive(product_id=product_input.id, additive_id=aditive.id,)
                        session_with_commit.add(relation_prod_addit)
                        await session_with_commit.flush()
                    












