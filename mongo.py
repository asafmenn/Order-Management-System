import os
import random
import string
from pydantic import BaseModel, Field
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from datetime import datetime
from pymongo import MongoClient

# Generate a random string of length 24 for the order_id upon creation a new order
def generate_random_alphanumeric_string(length):
    """
    Generate a random string of specified length containing
    both lowercase letters and digits.
    """
    characters = string.ascii_lowercase + string.digits
    random_string = ''.join(random.choice(characters) for i in range(length))
    return random_string


client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client["shop_db"]
orders_collection = db["orders"]


class Item(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int

class OrderResponse(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    items: List[Item]
    total_price: float
    status: str
    created_at: datetime
    updated_at: datetime


class OrderCreate(BaseModel):
    user_id: str
    items: List[Item]
    status: str

class OrderUpdate(BaseModel):
    user_id: Optional[str] = None
    items: Optional[List[Item]] = None
    status: Optional[str] = None


app = FastAPI()

from datetime import datetime

def serialize_order(order):
    order["_id"] = str(order["_id"])

    for field in ["created_at", "updated_at"]:
        value = order.get(field)
        if isinstance(value, datetime):
            order[field] = value.isoformat() + "Z"
        elif isinstance(value, str):
            order[field] = value
        else:
            raise ValueError(f"{field} is missing or invalid in order: {order['_id']}")

    return order


#   FOR VALIDATION PURPOSES
@app.get("/orders")
def get_all_orders():
    orders = list(orders_collection.find())
    if not orders:
        return {"message": "No orders found"}
    return [serialize_order(order) for order in orders]


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    order = orders_collection.find_one({"_id": order_id})
    if not order:
        raise HTTPException(status_code=404, detail=f"Order id '{order_id}' not found")

    # Convert _id to string if needed
    order["_id"] = str(order["_id"])

    # Format timestamps to be aligned as the post method call
    for field in ["created_at", "updated_at"]:
        if isinstance(order.get(field), datetime):
            order[field] = order[field].isoformat() + "Z"

    return order

@app.post("/orders")
def create_order(order: OrderCreate):
    total_price = sum(item.price * item.quantity for item in order.items)
    now = datetime.utcnow()
    new_order_id = generate_random_alphanumeric_string(24)

    order_doc = {
        "_id": new_order_id,
        "user_id": order.user_id,
        "items": [item.dict() for item in order.items],
        "total_price": total_price,
        "status": order.status,
        "created_at": now,
        "updated_at": now
    }

    result = orders_collection.insert_one(order_doc)
    order_doc["_id"] = str(result.inserted_id)
    order_doc["created_at"] = order_doc["created_at"].isoformat() + "Z"
    order_doc["updated_at"] = order_doc["updated_at"].isoformat() + "Z"

    return order_doc

@app.put("/orders/{order_id}")
def update_order(order_id: str, update: OrderUpdate):
    existing_order = orders_collection.find_one({"_id": order_id})
    if not existing_order:
        raise HTTPException(status_code=404, detail="Order not found")

    update_data = update.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields found for modification, order was not updated")

    if "items" in update_data and update_data["items"]:
        update_data["total_price"] = sum(
            item["price"] * item["quantity"] for item in update_data["items"]
        )
        update_data["items"] = [
            item.dict() if hasattr(item, "dict") else item for item in update_data["items"]
        ]

    update_data["updated_at"] = datetime.utcnow()

    orders_collection.update_one({"_id": order_id}, {"$set": update_data})

    updated_order = orders_collection.find_one({"_id": order_id})
    updated_order["_id"] = str(updated_order["_id"])
    updated_order["created_at"] = updated_order["created_at"].isoformat() + "Z"
    updated_order["updated_at"] = updated_order["updated_at"].isoformat() + "Z"

    return updated_order


@app.delete("/orders/{order_id}")
def delete_order(order_id: str):
    result = orders_collection.delete_one({"_id": order_id})

    if result.deleted_count == 1:
        return {"message": f"Order {order_id} successfully deleted."}
    else:
        raise HTTPException(status_code=404, detail="Order was not found or already deleted.")


