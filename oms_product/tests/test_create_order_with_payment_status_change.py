from oms_product.api_implementation.orders_manager import OrdersManager, PaymentMocker
from oms_product.logger import logger

def test_create_order_with_payment_status_change():
    """
        # TODO: FILL TEST DESCRIPTION HERE
        Test Steps:
            1. Create a new order.
            # TODO: FILL STEPS
    """

    ## INIT ##
    orders_manager = OrdersManager()
    payment_mocker = PaymentMocker()

    #############################################################
    logger.step("Create a new order with random user name and items")
    #############################################################
    status, resp, kwargs_create_order_1 = orders_manager.post_new_order()
    assert status, logger.error(f"Order failed with error: {resp.text}")

    #############################################################
    logger.step("Verify the random order is created successfully")
    #############################################################
    status, resp, kwargs_get_order_1 = orders_manager.get_order_by_order_id(kwargs_create_order_1["_id"])
    assert status, logger.error(f"Order was not located successfully in the DB")
    invalid_id = "nonExistingOrderId"

    #############################################################
    logger.step(f'Try to approve the order payment for non-existing order ID: {invalid_id}')
    #############################################################
    payment_status = payment_mocker.charge_payment(invalid_id, 1234.0)
    if payment_status['status'] == "success":
        updated_dict = {"status": "Confirmed"}
        status, resp, kwargs_shipped_status = orders_manager.update_order_details_by_id(kwargs_create_order_1["_id"],
                                                                               updated_dict)
        assert status, logger.error(f"Failed to update order: {resp.text}")
        assert kwargs_shipped_status["status"] == updated_dict["status"] == "Confirmed", logger.error(
            "Failed to update status to 'Confirmed'")

    #############################################################
    logger.step("Modify the status of the order if the payment was successful")
    #############################################################
    if payment_status['status'] == "success":
        updated_dict = {"status": "Confirmed"}
        status, resp, kwargs_shipped_status = orders_manager.update_order_details_by_id(kwargs_create_order_1["_id"],
                                                                               updated_dict)
        assert status, logger.error(f"Failed to update order: {resp.text}")
        assert kwargs_shipped_status["status"] == updated_dict["status"] == "Confirmed", logger.error(
            "Failed to update status to 'Confirmed'")
    else:
        #############################################################
        logger.step("Verify the order status wasn't changed as the card payment declined")
        #############################################################
        status, resp, kwargs_get_order_declined = orders_manager.get_order_by_order_id(kwargs_create_order_1["_id"])
        assert status, logger.error(f"Order was not located successfully in the DB")
        assert kwargs_get_order_declined["status"] == "Pending", logger.error("Failed to update status to 'Pending'")

    #############################################################
    logger.step(f'Approve the order payment for order ID: {kwargs_create_order_1["_id"]}')
    #############################################################
    payment_status = payment_mocker.charge_payment(kwargs_create_order_1["_id"], kwargs_create_order_1["total_price"])

    #############################################################
    logger.step("Modify the status of the order if the payment was successful")
    #############################################################
    if payment_status['status'] == "success":
        updated_dict = {"status": "Confirmed"}
        status, resp, kwargs_shipped_status = orders_manager.update_order_details_by_id(kwargs_create_order_1["_id"],
                                                                               updated_dict)
        assert status, logger.error(f"Failed to update order: {resp.text}")
        assert kwargs_shipped_status["status"] == updated_dict["status"] == "Confirmed", logger.error(
            "Failed to update status to 'Confirmed'")

        #############################################################
        logger.step("Verify the status of the order changed successfully")
        #############################################################
        status, resp, kwargs_get_order_2 = orders_manager.get_order_by_order_id(kwargs_create_order_1["_id"])
        assert status, logger.error(f"Order was not located successfully in the DB")
        assert kwargs_get_order_2["status"] == "Confirmed", logger.error(
            f"Failed to verify status for the order, Expected: 'Confirmed', Actual: '{kwargs_get_order_2['status']}'")