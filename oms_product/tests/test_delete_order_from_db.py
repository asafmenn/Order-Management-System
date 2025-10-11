import random
from oms_product.api_implementation.orders_manager import OrdersManager
from oms_product.logger import logger

def test_delete_order_from_db():
    """
        This test verifies the delete rest call, results in removing orders from the DB,
        Pre-requisite:
        - DB must contain at least one order.
        Test Steps:
            1. Get all orders in the DB.
            2. Choose a random order id to delete.
            3. Delete order from DB.
            4. Verify the order was deleted.
            5. Try to delete the same order again - Should result in 404 not found.

    """

    ## INIT ##
    orders_manager = OrdersManager()

    #############################################################
    logger.step("Get all the orders details from the DB")
    #############################################################
    status, resp, kwargs_get_orders = orders_manager.get_all_orders_in_db()
    assert status, logger.error(f"Failed to get all orders from the DB")

    #############################################################
    logger.step("Choose a random order id to delete")
    #############################################################
    random_order_id = random.choice(kwargs_get_orders)["_id"]

    #############################################################
    logger.step("Delete the random order from DB by its order id")
    #############################################################
    status, resp, kwargs_delete_order = orders_manager.delete_order_from_db(random_order_id)
    assert status, logger.error("Failed to delete the order from the DB")
    assert f"Order {random_order_id} successfully deleted." in kwargs_delete_order['message'], logger.error(
        "Order was not deleted from the DB")

    #############################################################
    logger.step("Validation: verify the deleted order doesn't exist in the DB anymore")
    #############################################################
    status, resp, kwargs_get_non_existing_order = orders_manager.get_order_by_order_id(random_order_id)
    assert not status, logger.error(f"Order was located in the DB even though the id was deleted from the DB")
    assert resp.status_code == 404, logger.error("Expected 404 but got {}".format(resp.status_code))

    #############################################################
    logger.step("Validation: Try to delete the same order again from the DB")
    #############################################################
    status, resp, kwargs_delete_non_existing_order = orders_manager.delete_order_from_db(random_order_id)
    assert not status, logger.error(f"Order was deleted from the DB even though the id was already deleted")
    assert resp.status_code == 404, logger.error("Expected 404 but got {}".format(resp.status_code))
