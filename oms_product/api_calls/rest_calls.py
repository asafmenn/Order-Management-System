import requests
from oms_product.logger import logger

# LOCAL FastAPI PATH


# TODO: ADD DOC STRINGS TO EACH METHOD
class RestCalls:
    def post_order(self, url, json_order):
        response = requests.post(url, json=json_order)
        return response

    def get_all_orders(self, url):
        response = requests.get(url)
        return response

    def get_order_by_id(self, url):
        response = requests.get(url)
        return response

    def put_order(self, url, updated_order):
        response = requests.put(url, json=updated_order)
        return response

    def delete_order(self, url):
        response = requests.delete(url)
        return response
