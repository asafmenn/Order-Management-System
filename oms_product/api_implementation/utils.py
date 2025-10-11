import random
import requests_mock
import requests
from oms_product.api_calls.rest_calls import RestCalls

from oms_product.logger import logger

class Utils:
    def __init__(self):
       self.rest_calls = RestCalls()

    BASE_URL = "http://127.0.0.1:8000"
# Dummy data for list items
    list_of_items = [
        {"product_id": "p001", "name": "Laptop", "price": 1200, "quantity": 1},
        {"product_id": "p002", "name": "Mouse", "price": 25, "quantity": 1},
        {"product_id": "p003", "name": "Keyboard", "price": 50, "quantity": 1},
        {"product_id": "p004", "name": "Headphones", "price": 40, "quantity": 1},
        {"product_id": "p005", "name": "Laptop Charger", "price": 80, "quantity": 1},
        {"product_id": "p006", "name": "SD Card", "price": 20, "quantity": 1},
        {"product_id": "p007", "name": "Docking Station", "price": 200, "quantity": 1},
        {"product_id": "p008", "name": "HD Screen", "price": 150, "quantity": 1}
    ]
# Mocking approved users
    list_of_users = [
        "user1", "user2", "user3", "user4", "user5", "user6", "user7", "user8",
        "Rafa", "Federer", "Alcaraz", "Rodic", "Andy_Mary"
    ]

    create_order_json_body = {
        "user_id": "",
        "items": "",
        "status": "Pending"
    }

    def create_random_list_of_items(self, number_of_items, quantity_for_item=1):
        """ This method creates a list of random items and quantity
        :param number_of_items: number of items to create
        :param quantity_for_item: number of items to purchase
         :return: list of random items """
        listed_items = random.sample(Utils.list_of_items, number_of_items)
        if quantity_for_item:
            for product_item in listed_items:
                product_item["quantity"] = quantity_for_item

        return listed_items

    def get_random_user_name(self):
        """ This method returns a random username from the list of users
         :return: random username """
        return random.choice(Utils.list_of_users)

    def post_new_order(self, user_name="", list_of_items=None, order_status="Pending"):
        """ This method posts a new order to a designated user
        :param user_name: name of the user
        :param list_of_items: list of items to purchase, if None - will generate a random order
        :param order_status: status of the order, by default will be set to 'Pending'
        :return: status, response, kwargs_created_order"""
        status = False
        kwargs_new_order = {}

        if not user_name:
            user_name = self.get_random_user_name()
            logger.info(f"User name: {user_name}")
        if not list_of_items:
            list_of_items = self.create_random_list_of_items(random.randint(1, len(Utils.list_of_items)), quantity_for_item=random.randint(1, 3))
            logger.info(f"List of items: {list_of_items}")
        json_body = Utils.create_order_json_body

        json_body["user_id"] = user_name
        json_body["items"] = list_of_items
        json_body["status"] = order_status

        post_url = f"{Utils.BASE_URL}/order"
        response = self.rest_calls.post_order(post_url, json_body)
        if response.ok:
            json_response = response.json()
            status = True
            logger.info(f"Order created successfully: {response.text}")
            kwargs_new_order = json_response
            return status, response, kwargs_new_order
        else:
            logger.error(f"Order failed with error: {response.text}")
            return status, response, kwargs_new_order

    def update_order_details_by_id(self, order_id, updated_dict):
        """ This method updates the details of a specific order
        :param order_id: id of the order to update
        :param updated_dict: updated details of the order.
                             can hold the modified items (list), status, user_id
        :return: status, response, kwargs_updated_order"""
        status = False
        kwargs_modified_order = {}

        json_body = {
            "items": updated_dict.get("items"),
            "status": updated_dict.get("status"),
            "user_id": updated_dict.get("user_id")
        }

        for key, value in json_body.copy().items():   # Using  .copy() to avoid exception when deleting keys
            if not value:
                del json_body[key]

        update_url = f"{Utils.BASE_URL}/order/{order_id}"
        response = self.rest_calls.put_order(update_url, json_body)
        if response.ok:
            status = True
            logger.info(f"Order created successfully: {response.text}")
            kwargs_modified_order = response.json()
            return status, response, kwargs_modified_order

        elif response.status_code == 404:
            logger.info(f"Order was not found and modified with id: {order_id}")
            return status, response, kwargs_modified_order

        elif response.status_code == 400 and "No fields found for modification" in response.text:
            status = True
            logger.info(f"Order was not modified with id: {order_id}")
            kwargs_modified_order = response.json()
            return status, response, kwargs_modified_order

        else:
            logger.error(f"Order update failed with error: {response.text}")
            return status, response, kwargs_modified_order

    def get_order_by_order_id(self, order_id):
        """ This method returns the details of a specific order by its id
        :param order_id: id of the order
        :return: status, response, kwargs_get_order"""
        status = False
        kwargs_get_order = {}

        get_order_url = f"{Utils.BASE_URL}/order/{order_id}"
        response = self.rest_calls.get_order_by_id(get_order_url)
        if response.ok:
            status = True
            logger.info(f"Order was found: {response.text}")
            kwargs_get_order = response.json()
            return status, response, kwargs_get_order

        elif response.status_code == 404:
            logger.warning(f"Order id was not found in the DB: '{order_id}'")
            kwargs_get_order = response.json()
            return status, response, kwargs_get_order

        else:
            logger.error(f"Get order details failed with error: {response.text}")
            return status, response, kwargs_get_order


    def get_all_orders_in_db(self):
        """ This method returns a list of all orders in the DB
        :return: status, response, kwargs_all_orders
        * FOR INTERNAL USE - DEBUGGING AND VALIDATIONS * """
        status = False
        response = None
        kwargs_get_all_orders = {}

        get_all_url = f"{Utils.BASE_URL}/orders"
        response = self.rest_calls.get_all_orders(get_all_url)
        if response.ok:
            json_response = response.json()
            status = True
            logger.info(f"Successfully found: {len(json_response)} orders in DB")
            kwargs_get_all_orders = json_response
            return status, response, kwargs_get_all_orders
        else:
            logger.error(f"Failed to retrieve orders from DB: {response.text}")
            return status, response, kwargs_get_all_orders


    def delete_order_from_db(self, order_id):
        """ This method deletes a specific order from DB by its order id
        :param order_id: id of the order to delete
        :return: status, response, kwargs_delete_order """
        status = False
        response = None
        kwargs_delete_order = {}

        delete_url = f"{Utils.BASE_URL}/order/{order_id}"
        response = self.rest_calls.delete_order(delete_url)
        if response.ok:
            status = True
            logger.info(f"Successfully deleted: {order_id} from the DB")
            kwargs_delete_order = response.json()
            return status, response, kwargs_delete_order

        elif response.status_code == 404:
            logger.warning(f"Order id was not found in the DB: '{order_id}'")
            kwargs_delete_order = response.json()
            return status, response, kwargs_delete_order
        else:
            logger.error(f"Failed to delete order from DB: {response.text}")
            return status, response, kwargs_delete_order


class PaymentMocker:
    def __init__(self):
        self.utils = Utils()

    def charge_payment(self, order_id, total_price):
        """ This method charges a payment for an order, The method will check if the order_id exists in the DB -
         if so will charge the payment else will decline
         :param order_id: id of the order to charge
         :param total_price: total price of the order to charge
         :return: payment_result - None - for a decline transaction, else transaction successful
         """
        logger.step("Validate if the order_id is valid")
        payment_result = None
        # Verifying if the order_id exists in the DB - we'll decline the transaction if not exist
        status, response, kwargs_get = self.utils.get_order_by_order_id(order_id)
        if not status:
            logger.warning(f"Order id was not found in the DB: '{order_id}', Card will not be charged")
            success_payment = "declined"
        else:
            logger.info(f"Order id was found in the DB: '{order_id}', Card will be charged")
            success_payment = "success"

        with requests_mock.Mocker() as mocker:
            # Dummy URL to simulate the payment process
            mocker.post("https://oms-payment.com/charge", json={
                "status": success_payment,
                "transaction_id": f"tx{random.randint(100, 1000)}",   # Generate random transaction no.
            })

            # Simulate calling the payment service by its order_id and total price
            payment_response = requests.post("https://oms-payment.com/charge", json={
                "order_id": order_id,
                "amount": total_price
            })

            if payment_response.status_code == 200:
                payment_result = payment_response.json()
                return payment_result
            else:
                logger.error(f"Failed to charge payment: {payment_response.text}")
                return payment_result




