import csv
import random
from pathlib import Path

random.seed(42)

CATEGORIES = ["clothing", "electronics", "hygiene", "digital"]
RETURN_REASONS = ["wrong_size", "damaged", "changed_mind", "not_as_described"]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_ROOT / "data" / "returns.csv"

def generate_records(count=1000, customers=200):
    # Every customer gets at least one return; the rest are spread randomly.
    owners = list(range(1, customers + 1))
    owners += [random.randint(1, customers) for _ in range(count - customers)]
    random.shuffle(owners)

    profiles = {}
    for customer in range(1, customers + 1):
        returns = owners.count(customer)
        total_orders = max(returns, round(returns / random.uniform(0.05, 0.9)))
        profiles[customer] = {
            "account_age_days": random.randint(30, 2000),
            "total_orders": total_orders,
            "return_ratio": round(returns / total_orders, 4),
        }

    records = []
    for number, customer in enumerate(owners, start=1):
        profile = profiles[customer]
        abuse_chance = 0.45 if profile["return_ratio"] > 0.5 else 0.05

        records.append({
            "customer_id": f"CUST-{customer:04d}",
            "order_id": f"ORD-{number:04d}",
            **profile,
            "item_category": random.choice(CATEGORIES),
            "delivery_to_return_days": random.randint(1, 60),
            "claim_amount": round(random.uniform(200, 15000), 2),
            "return_reason": random.choice(RETURN_REASONS),
            "is_abuse": int(random.random() < abuse_chance),
            "is_holiday_sale": int(random.random() < 0.2),
        })

    return records

def save_records(records):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        fieldnames = records[0].keys()
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Saved {len(records)} records to {OUTPUT_FILE}")


if __name__ == "__main__":
    records = generate_records()
    save_records(records)