from oms_product.api_implementation.orders_manager import OrdersManager
from oms_product.logger import logger

def test_update_existing_order():
    """
        This test updates (modifies) an existing order with different combinations.
        Test Steps:
            1. Create a new order.
            2. Update an existing order (status and items list).
            3. Check if an existing order is updated in DB correctly.
            4. Verify other fields were remained intact.
            5. Verify the updated_at date field was modified.
            6. Update the same order again (status).
            7. Verify the updated order status was modified.
            8. Try to update without any change and verify the error message and status code -
               Order should not be modified.
            9. Try to update a non-existing order id and verify the status code.
    """

    ## INIT ##
    orders_manager = OrdersManager()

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

    #############################################################
    logger.step("Verify the id, user name, items and status is correct from the post and get calls")
    #############################################################
    assert kwargs_create_order_1["_id"] == kwargs_get_order_1["_id"], logger.error("Order IDs do not match")
    assert kwargs_create_order_1["user_id"] == kwargs_get_order_1["user_id"], logger.error("User names do not match")
    assert kwargs_create_order_1["items"] == kwargs_get_order_1["items"], logger.error("Items do not match")
    assert kwargs_create_order_1["status"] == kwargs_get_order_1["status"], logger.error("Order status does not match")

    #############################################################
    logger.step("Update an existing order to hold only 1 laptop with 'Confirmed' status")
    #############################################################
    updated_dict = {
        "items": [{"product_id": "p001", "name": "Laptop", "price": 1200, "quantity": 1}],
        "status": "Confirmed"}
    status, resp, kwargs_update_order = orders_manager.update_order_details_by_id(kwargs_get_order_1["_id"], updated_dict)
    assert status, logger.error(f"Order failed with error: {resp.text}")


    #############################################################
    logger.step("Verify the order is updated successfully")
    #############################################################
    status, resp, kwargs_get_modified_order = orders_manager.get_order_by_order_id(kwargs_update_order["_id"])
    assert status, logger.error("Failed to find the modified order in the DB")
    assert kwargs_get_modified_order["status"] == kwargs_update_order["status"] == "Confirmed", logger.error(
        "Failed to verify the status modification to 'Confirmed'")
    assert kwargs_get_modified_order["status"] != kwargs_create_order_1["status"], logger.error("Failed to verify the status")

    #############################################################
    logger.step("Verify the user name remained the same")
    #############################################################
    assert kwargs_get_modified_order["user_id"] == kwargs_create_order_1["user_id"], logger.error(
        "Failed to verify the user name remained intact")

    #############################################################
    logger.step("Verify the created_at date and the updated_at date are not the same")
    #############################################################
    assert kwargs_get_modified_order["created_at"] != kwargs_get_modified_order["updated_at"], logger.error(
        "Failed to verify the created_at and updated_at date")

    #############################################################
    logger.step("Update the status of the order from 'Confirmed' to 'Shipped'")
    #############################################################
    updated_dict_2 = {"status": "Shipped"}
    status, resp, kwargs_shipped_status = orders_manager.update_order_details_by_id(kwargs_get_modified_order["_id"],
                                                                         updated_dict_2)
    assert status, logger.error(f"Failed to update order: {resp.text}")
    assert kwargs_shipped_status["status"] == updated_dict_2["status"], logger.error(
        "Failed to update status to 'Shipped'")

    #############################################################
    logger.step("Verify if the updated dict is empty (No changes to the order), returns 'Bad request' 400 from the API")
    #############################################################
    updated_dict_3 = {}
    status, resp, kwargs_no_change_order = orders_manager.update_order_details_by_id(kwargs_shipped_status["_id"],
                                                                            updated_dict_3)
    assert status, logger.error(f"Failed to update order: {resp.text}")
    assert resp.status_code == 400, logger.error("Failed to verify the status code for empty modified dict")
    assert "order was not updated" in kwargs_no_change_order['detail'], logger.error(
        "Failed to verify the error message")

    #############################################################
    logger.step("Try to update by a non existing order id")
    #############################################################
    invalid_order_id = "invalidOrderId123"
    updated_dict_4 = {
        "items": [{"product_id": "p011", "name": "MacBook", "price": 3200, "quantity": 2}],
        "status": "Pending"}
    status, resp, kwargs_update_order = orders_manager.update_order_details_by_id(invalid_order_id, updated_dict_4)
    assert not status, logger.error(f"Unexpected response for invalid ID: {resp.text}")
    assert resp.status_code == 404, logger.error("Unexpected status code for invalid ID, Expected 404")