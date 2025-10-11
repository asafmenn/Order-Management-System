import requests

# LOCAL FastAPI PATH


# TODO: ADD DOC STRINGS TO EACH METHOD
class RestCalls:
    BASE_URL = "http://127.0.0.1:8000"

    def post_order(self, json_order):
        """ POST method for creating a new order
        :param json_order: object that holds information about the order
        :return response """
        post_url = f"{RestCalls.BASE_URL}/orders"
        response = requests.post(post_url, json=json_order)
        return response

    def get_all_orders(self):
        """ GET method for getting all orders
        :return response """
        get_all_orders_url = f"{RestCalls.BASE_URL}/orders"
        response = requests.get(get_all_orders_url)
        return response

    def get_order_by_id(self, order_id):
        """ GET method for getting an order by id
        :param order_id: id of the order
        :return response """
        get_by_id_url = f"{RestCalls.BASE_URL}/orders/{order_id}"
        response = requests.get(get_by_id_url)
        return response

    def put_order(self, order_id, updated_order):
        """ PUT method for modifying an order
        :param order_id: id of the order
        :param updated_order: object that holds the changes of the order
        :return response """
        update_order_url = f"{RestCalls.BASE_URL}/orders123/{order_id}"
        response = requests.put(update_order_url, json=updated_order)
        return response

    def delete_order(self, order_id):
        """ DELETE method for deleting an order
        :param order_id: id of the order
        :return response """
        delete_by_id_url = f"{RestCalls.BASE_URL}/orders/{order_id}"
        response = requests.delete(delete_by_id_url)
        return response
