
import os
import aiohttp
import typing
from datetime import datetime, timedelta

from database.models import Cart


import aiohttp
import asyncio

class RestClient:
    timeout = aiohttp.ClientTimeout(total=3)

    def __init__(self, base_url):
        self.base_url = base_url

    async def get(self, endpoint, params=None, headers=None):
        url = f"{self.base_url}/{endpoint}"
        async with aiohttp.ClientSession(timeout=self.timeout, headers=headers) as session:
            async with session.get(url, params=params) as response:
                return await self._handle_response(response)

    async def post(self, endpoint, data=None, json=None, headers=None):
        url = f"{self.base_url}/{endpoint}"
        async with aiohttp.ClientSession(timeout=self.timeout, headers=headers) as session:
            async with session.post(url, data=data, json=json) as response:
                # return await self._handle_response(response)
                return await response.json()

    async def _handle_response(self, response):
        if response.status == 200:
            return await response.json()
        else:
            response.raise_for_status()



class ApiClient:
    def __init__(self, base_url):
        self.client = RestClient(base_url)

    async def get_token(self):
        url, data = await self.create_token_data()
        # return await self.client.get("posts")
        return await self.client.post(endpoint=url, json=data)

    async def create_order(self, carts: typing.Tuple, num_order: int):
        response = await self.get_token()
        print("_____________________________________")
        print("response TOKEN ", response)
        print("_____________________________________")
        # return await self.client.post("posts", json={"title": title, "body": body, "userId": user_id})
        url, data = await self.create_order_data(carts=carts, num_order=num_order)
        headers = await self.get_header_with_token(response['token'])
        
        print(url)
        print(data)
        print(headers)
        return await self.client.post(endpoint=url, json=data, headers=headers)
    
    async def get_menu(self):
        response = await self.get_token()
        print("_____________________________________")
        print("response TOKEN ", response)
        print("_____________________________________")
        url, data = await self.create_get_menu_data()
        headers = await self.get_header_with_token(response['token'])
        print(url)
        print(data)
        print(headers)
        return await self.client.post(endpoint=url, json=data, headers=headers)

    async def get_header_with_token(self, token: str):
        return {
        'Authorization': f'Bearer {token}',  # Используйте Bearer токен
        'Content-Type': 'application/json'     # Указываем тип контента
    }
    
    async def create_order_data(self, carts: typing.Tuple, num_order: int)-> typing.Tuple[str, str]:
        # если добавки потенциально есть то надо проверить есть ли в корзине у этой позиции добавка
        now = datetime.now() + timedelta(minutes=30)
        formatted_time = now.strftime("%Y-%m-%d %H:%M:%S")
        url = "api/1/deliveries/create" 
        data = {
                "organizationId": f"{os.getenv('ORGANIZATION_ID')}",
                "terminalGroupId": "8d1a87fc-13a5-f925-018d-826738880064",
                "order": { 
                    "sourceKey":"--", 
                    "phone": "+70000000000",
                    "orderTypeId":"5b1508f9-fe5b-d6af-cb8d-043af587d5c2", 
                    "completeBefore": f"{formatted_time}.000", # 2024-11-09 16:00:00.123
                    "comment": f"Номер заказа у клиента: {num_order}",
                    "items":[ 
                    ]
                }
        }
        for item in carts:
            data['order']['items'].append(
                {
                    "productId":f"{item.product.iiko_id}",
                    "type":"Product",
                    "amount":f"{item.quantity}",
                }
            ) 
            if item.additive_id:
                data['order']['items'][-1]['modifiers'] = [
                {
                    "productId":f"{item.additive.iiko_id}", # соевое M"
                    "amount": 1.0,
                    "productGroupId":f"{item.additive.productGroupId_ikko}"
                }]
        return url, data

    async def create_token_data(self) -> typing.Tuple[str, str]:
        url = "api/1/access_token" 
        data = {"apiLogin": f"{os.getenv('API_LOGIN')}"}
        return url, data
    
    async def create_get_menu_data(self) -> typing.Tuple[str, str]:
        url = "api/1/nomenclature" 
        data = {"organizationId": f"{os.getenv('ORGANIZATION_ID')}", "startRevision": 0}
        return url, data



