from mongo import generate_random_alphanumeric_string
from oms_product.api_implementation.orders_manager import OrdersManager
from oms_product.logger import logger

def test_get_invalid_order_in_db_rainy():
    """
        This test verifies the rainy scenario (invalid case) where an order id does not exist in the DB
        Test Steps:
            1. Generate a random invalid id.
            2. Retrieve all the orders from the DB.
            3. Verify the invalid generated id doesn't exist in the DB, if so, modify the random invalid id
            4. Try to get the order details from the DB for the non-existing id - Should result in 404 'not found'.

    """

    ## INIT ##
    orders_manager = OrdersManager()
    # Generates a random user with 5 additional digits
    random_invalid_id = generate_random_alphanumeric_string(24)

    #############################################################
    logger.step("Get all the orders from the DB")
    #############################################################
    status, resp, kwargs_get_orders = orders_manager.get_all_orders_in_db()
    assert status, logger.error(f"Failed to get orders from the DB")

    #############################################################
    logger.step("Verify the generated random order doesn't appear in the DB")
    #############################################################
    if any(order["_id"] == random_invalid_id for order in kwargs_get_orders):
        logger.info("Generated random order appears in the DB, modifying its 3 last digits to 111")
        random_invalid_id = random_invalid_id[0:22] + "111"

    #############################################################
    logger.step("Try to get order details from DB by invalid id")
    #############################################################
    status, resp, kwargs_get_invalid_order = orders_manager.get_order_by_order_id(random_invalid_id)
    assert not status, logger.error(f"Order was located in the DB even though the id is not the DB")
    assert resp.status_code == 404, logger.error("Expected 404 but got {}".format(resp.status_code))
