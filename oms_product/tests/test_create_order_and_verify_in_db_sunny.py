import random
import pytest
import string
from oms_product.logger import logger
from oms_product.api_implementation.orders_manager import OrdersManager

@pytest.mark.parametrize("order_status", [
    "Pending",
    "Confirmed",
    "Shipped"
])
def test_create_order_and_verify_in_db_sunny(order_status):
    """
        This test creates a new order given an applicable user_id, items (list) and status,
        will create 2 orders in the DB;
            1. generates a random order (user, items),
            2. generates for a pre-defined user and items list.

        In Addition, This is a parametrized test for all the statuses; "Pending", "Confirmed", "Shipped" - means
            it will run 3 times 1 for each status.

        Test Steps:
            1. Generate a random username.
            2. Create a new random order.
            3. Verify the order is created successfully.
            4. Assign a pre-defined items to the generated username.
            5. Create an order for the generated username.
            6. Verify the order is created successfully.

    """

    ## INIT ##
    orders_manager = OrdersManager()
    # Generates a random user with 5 additional digits
    user_name = "user" + ''.join(random.choice(string.digits) for _ in range(5))

    #############################################################
    logger.step(f"Random generated user: '{user_name}'")
    #############################################################

    #############################################################
    logger.step("Create a new order with random user name and items")
    #############################################################
    status, resp, kwargs_create_1 = orders_manager.post_new_order(order_status=order_status)
    assert status, logger.error(f"Order failed with error: {resp.text}")

    #############################################################
    logger.step("Verify the random order is created successfully")
    #############################################################
    status, resp, kwargs_get_order_1 = orders_manager.get_order_by_order_id(kwargs_create_1["_id"])
    assert status, logger.error(f"Order was located successfully in the DB")

    #############################################################
    logger.step("Verify the id, user name, items and status is correct from the post and get calls")
    #############################################################
    assert kwargs_create_1["_id"] == kwargs_get_order_1["_id"], logger.error("Order IDs do not match")
    assert kwargs_create_1["user_id"] == kwargs_get_order_1["user_id"], logger.error("User names do not match")
    assert kwargs_create_1["items"] == kwargs_get_order_1["items"], logger.error("Items do not match")
    assert kwargs_create_1["status"] == kwargs_get_order_1["status"] == order_status, logger.error("Order status does not match")

    #############################################################
    logger.step(f"Create another order with a user: {user_name}")
    #############################################################
    user_items = [
        {"product_id": "p001", "name": "Laptop", "price": 1200, "quantity": 1},
        {"product_id": "p002", "name": "Mouse", "price": 25, "quantity": 2}
                  ]

    status, resp, kwargs_create_order_2 = orders_manager.post_new_order(user_name=user_name,
                                                               list_of_items=user_items,
                                                               order_status=order_status)
    assert status, logger.error(f"Order failed with error: {resp.text}")

    #############################################################
    logger.step("Verify the 2nd order was created successfully")
    #############################################################
    status, resp, kwargs_get_order_2 = orders_manager.get_order_by_order_id(kwargs_create_order_2["_id"])
    assert status, logger.error(f"Order was located successfully in the DB")

    #############################################################
    logger.step("Verify the id, user name, items and status is correct from the post and get calls")
    #############################################################
    assert kwargs_create_order_2["_id"] == kwargs_get_order_2["_id"], logger.error("Order IDs do not match")
    assert kwargs_create_order_2["user_id"] == kwargs_get_order_2["user_id"], logger.error("User names do not match")
    assert kwargs_create_order_2["items"] == kwargs_get_order_2["items"], logger.error("Items do not match")
    assert kwargs_create_order_2["status"] == kwargs_get_order_2["status"] == order_status, logger.error(
        f"Order status does not match to {order_status}")

