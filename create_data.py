import random
from datetime import datetime, timedelta
import pandas as pd

# Set seed for reproducible synthetic patterns
random.seed(42)

products = [
    (
        "P101",
        "UltraFit Running Shoes",
        "Apparel",
        [
            ("Wrong Size", "Runs way too small, couldn't fit my feet in."),
            ("Wrong Size", "Sizing is completely off. Order a size up."),
            ("Poor Quality", "Sole started peeling off after two days."),
            ("Wrong Size", "Tight around the toes, very uncomfortable."),
        ],
        120.00,
    ),
    (
        "P102",
        "Wireless Noise-Canceling Headphones",
        "Electronics",
        [
            ("Defective", "Right earbud stopped working on day 3."),
            ("Delivery Issue", "Box arrived completely crushed."),
            ("Poor Quality", "Bluetooth keeps disconnecting constantly."),
            ("Defective", "Won't charge even with original cable."),
        ],
        199.99,
    ),
    (
        "P103",
        "Ceramic Coffee Mug Set",
        "Home & Kitchen",
        [
            ("Damaged Item", "Two mugs arrived broken in pieces."),
            ("Damaged Item", "Handle was snapped off inside the box."),
            ("Color Mismatch", "Color is far lighter than shown in photos."),
            ("Damaged Item", "Inadequate bubble wrap, shattered product."),
        ],
        34.50,
    ),
    (
        "P104",
        "Breathable Cotton T-Shirt",
        "Apparel",
        [
            ("Poor Quality", "Shrank two sizes after the first wash."),
            ("Color Mismatch", "Ordered black, received dark grey."),
            ("Wrong Size", "Sleeves are way too loose."),
            ("Changed Mind", "Didn't like how it looked on me."),
        ],
        25.00,
    ),
    (
        "P105",
        "Smart Fitness Tracker",
        "Electronics",
        [
            ("Defective", "Heart rate sensor gives wildly incorrect readings."),
            ("Poor Quality", "Screen scratched within hours of normal use."),
            ("Wrong Item", "Received older gen model instead of latest."),
            ("Defective", "App refuses to sync with Android phones."),
        ],
        89.99,
    ),
]

data = []
start_date = datetime(2026, 6, 1)

for i in range(1, 251):
    prod_id, prod_name, category, issue_pool, price = random.choice(products)
    reason, comment = random.choice(issue_pool)

    # Random date within 90 days
    random_days = random.randint(0, 89)
    return_date = (start_date + timedelta(days=random_days)).strftime(
        "%Y-%m-%d"
    )

    data.append({
        "return_id": f"RET-{1000 + i}",
        "order_id": f"ORD-{5000 + random.randint(1, 500)}",
        "product_id": prod_id,
        "product_name": prod_name,
        "category": category,
        "declared_reason": reason,
        "customer_comment": comment,
        "rating": random.choices([1, 2, 3, 4], weights=[0.5, 0.3, 0.15, 0.05])[
            0
        ],
        "return_date": return_date,
        "item_price": price,
    })

df = pd.DataFrame(data)
df.to_csv("returns_data.csv", index=False)
print("Successfully generated 'returns_data.csv' with 250 records.")