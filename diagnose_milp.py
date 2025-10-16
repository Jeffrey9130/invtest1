import requests
import json

BASE_URL = "https://app-uneubyxm.fly.dev"

def login():
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": "admin@example.com", "password": "admin123"}
    )
    return response.json()["access_token"]

def analyze_data(token):
    headers = {"Authorization": f"Bearer {token}"}
    
    inventory = requests.get(f"{BASE_URL}/api/data/current-inventory", headers=headers).json()["data"]
    demand = requests.get(f"{BASE_URL}/api/data/demand-forecast", headers=headers).json()["data"]
    capacity = requests.get(f"{BASE_URL}/api/data/warehouse-capacity", headers=headers).json()["data"]
    
    print("=" * 80)
    print("INVENTORY ANALYSIS")
    print("=" * 80)
    
    for item in inventory:
        sku = item["sku_code"]
        wh = item["warehouse_code"]
        inv_qty = item["current_quantity"]
        
        demand_item = next((d for d in demand if d["sku_code"] == sku and d["warehouse_code"] == wh), None)
        dem_qty = demand_item["expected_demand"] if demand_item else 0
        
        surplus = inv_qty - dem_qty
        print(f"{sku}@{wh}: Inventory={inv_qty}, Demand={dem_qty}, Surplus/Deficit={surplus:+d}")
    
    print("\n" + "=" * 80)
    print("WAREHOUSE CAPACITY")
    print("=" * 80)
    
    for cap in capacity:
        wh = cap["warehouse_code"]
        max_cap = cap["max_capacity"]
        
        total_inv = sum(item["current_quantity"] for item in inventory if item["warehouse_code"] == wh)
        total_demand = sum(d["expected_demand"] for d in demand if d["warehouse_code"] == wh)
        
        print(f"{wh}: Current={total_inv}/{max_cap} ({total_inv/max_cap*100:.1f}%), Total Demand={total_demand}")
    
    print("\n" + "=" * 80)
    print("GLOBAL SUPPLY VS DEMAND")
    print("=" * 80)
    
    by_sku = {}
    for item in inventory:
        sku = item["sku_code"]
        if sku not in by_sku:
            by_sku[sku] = {"total_inv": 0, "total_demand": 0}
        by_sku[sku]["total_inv"] += item["current_quantity"]
    
    for item in demand:
        sku = item["sku_code"]
        if sku in by_sku:
            by_sku[sku]["total_demand"] += item["expected_demand"]
    
    for sku, data in by_sku.items():
        total_inv = data["total_inv"]
        total_demand = data["total_demand"]
        balance = total_inv - total_demand
        print(f"{sku}: Total Inventory={total_inv}, Total Demand={total_demand}, Global Balance={balance:+d}")

if __name__ == "__main__":
    print("Logging in...")
    token = login()
    print("✓ Login successful\n")
    
    analyze_data(token)
