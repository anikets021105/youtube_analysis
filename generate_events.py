import json
import random
from datetime import datetime

# possible values
users = [101, 102, 103, 104, 105]
products = ["Shoes", "Phone", "Laptop", "Watch", "Headphones"]
events = ["product_search", "product_click", "add_to_cart", "purchase"]

data = []

# generate 50 events
for i in range(50):
    event = {
        "user_id": random.choice(users),
        "event_type": random.choice(events),
        "product_id": random.choice(products),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data.append(event)

# save to JSON file
with open("ecommerce_events.json", "w") as file:
    json.dump(data, file, indent=4)

print("E-commerce event data generated successfully!")
