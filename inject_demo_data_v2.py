import requests
import pandas as pd
import io

BASE_URL = "https://app-uneubyxm.fly.dev"

def login():
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": "admin@example.com", "password": "admin123"}
    )
    if response.status_code != 200:
        print(f"Login failed: {response.text}")
        return None
    return response.json()["access_token"]

def create_excel_data():
    sku_master_data = [
        {"sku_code": "SKU001", "sku_name": "高端电子产品A", "sku_description": "高价值、易损耗产品"},
        {"sku_code": "SKU002", "sku_name": "日用消费品B", "sku_description": "低价值、快周转产品"},
        {"sku_code": "SKU003", "sku_name": "季节性商品C", "sku_description": "季节波动大的商品"},
        {"sku_code": "SKU004", "sku_name": "工业原料D", "sku_description": "大批量、低频次产品"},
        {"sku_code": "SKU005", "sku_name": "生鲜食品E", "sku_description": "高时效性产品"},
        {"sku_code": "SKU006", "sku_name": "奢侈品F", "sku_description": "高价值、低周转产品"},
    ]
    
    warehouse_master_data = [
        {
            "warehouse_code": "W01",
            "warehouse_name": "北京中央仓",
            "warehouse_type": "中央仓",
            "warehouse_address": "北京市朝阳区物流园区A座",
            "warehouse_location": "北京",
            "longitude": 116.4074,
            "latitude": 39.9042,
            "status": "active"
        },
        {
            "warehouse_code": "W02",
            "warehouse_name": "上海东区仓",
            "warehouse_type": "区域仓",
            "warehouse_address": "上海市浦东新区物流基地B区",
            "warehouse_location": "上海",
            "longitude": 121.4737,
            "latitude": 31.2304,
            "status": "active"
        },
        {
            "warehouse_code": "W03",
            "warehouse_name": "广州南区仓",
            "warehouse_type": "区域仓",
            "warehouse_address": "广州市番禺区物流中心C栋",
            "warehouse_location": "广州",
            "longitude": 113.2644,
            "latitude": 23.1291,
            "status": "active"
        }
    ]
    
    current_inventory_data = [
        {"sku_code": "SKU001", "warehouse_code": "W01", "current_quantity": 500},
        {"sku_code": "SKU001", "warehouse_code": "W02", "current_quantity": 50},
        {"sku_code": "SKU001", "warehouse_code": "W03", "current_quantity": 200},
        {"sku_code": "SKU002", "warehouse_code": "W01", "current_quantity": 80},
        {"sku_code": "SKU002", "warehouse_code": "W02", "current_quantity": 800},
        {"sku_code": "SKU002", "warehouse_code": "W03", "current_quantity": 100},
        {"sku_code": "SKU003", "warehouse_code": "W01", "current_quantity": 300},
        {"sku_code": "SKU003", "warehouse_code": "W02", "current_quantity": 100},
        {"sku_code": "SKU003", "warehouse_code": "W03", "current_quantity": 600},
        {"sku_code": "SKU004", "warehouse_code": "W01", "current_quantity": 1000},
        {"sku_code": "SKU004", "warehouse_code": "W02", "current_quantity": 800},
        {"sku_code": "SKU004", "warehouse_code": "W03", "current_quantity": 900},
        {"sku_code": "SKU005", "warehouse_code": "W01", "current_quantity": 50},
        {"sku_code": "SKU005", "warehouse_code": "W02", "current_quantity": 60},
        {"sku_code": "SKU005", "warehouse_code": "W03", "current_quantity": 40},
        {"sku_code": "SKU006", "warehouse_code": "W01", "current_quantity": 0},
        {"sku_code": "SKU006", "warehouse_code": "W02", "current_quantity": 150},
        {"sku_code": "SKU006", "warehouse_code": "W03", "current_quantity": 100},
    ]
    
    demand_forecast_data = [
        {"sku_code": "SKU001", "warehouse_code": "W01", "expected_demand": 300},
        {"sku_code": "SKU001", "warehouse_code": "W02", "expected_demand": 250},
        {"sku_code": "SKU001", "warehouse_code": "W03", "expected_demand": 200},
        {"sku_code": "SKU002", "warehouse_code": "W01", "expected_demand": 400},
        {"sku_code": "SKU002", "warehouse_code": "W02", "expected_demand": 300},
        {"sku_code": "SKU002", "warehouse_code": "W03", "expected_demand": 350},
        {"sku_code": "SKU003", "warehouse_code": "W01", "expected_demand": 280},
        {"sku_code": "SKU003", "warehouse_code": "W02", "expected_demand": 320},
        {"sku_code": "SKU003", "warehouse_code": "W03", "expected_demand": 250},
        {"sku_code": "SKU004", "warehouse_code": "W01", "expected_demand": 800},
        {"sku_code": "SKU004", "warehouse_code": "W02", "expected_demand": 700},
        {"sku_code": "SKU004", "warehouse_code": "W03", "expected_demand": 750},
        {"sku_code": "SKU005", "warehouse_code": "W01", "expected_demand": 200},
        {"sku_code": "SKU005", "warehouse_code": "W02", "expected_demand": 180},
        {"sku_code": "SKU005", "warehouse_code": "W03", "expected_demand": 150},
        {"sku_code": "SKU006", "warehouse_code": "W01", "expected_demand": 100},
        {"sku_code": "SKU006", "warehouse_code": "W02", "expected_demand": 80},
        {"sku_code": "SKU006", "warehouse_code": "W03", "expected_demand": 60},
    ]
    
    transport_cost_data = [
        {"from_warehouse": "W01", "to_warehouse": "W02", "unit_transport_cost": 5.0},
        {"from_warehouse": "W01", "to_warehouse": "W03", "unit_transport_cost": 8.0},
        {"from_warehouse": "W02", "to_warehouse": "W01", "unit_transport_cost": 5.0},
        {"from_warehouse": "W02", "to_warehouse": "W03", "unit_transport_cost": 6.0},
        {"from_warehouse": "W03", "to_warehouse": "W01", "unit_transport_cost": 8.0},
        {"from_warehouse": "W03", "to_warehouse": "W02", "unit_transport_cost": 6.0},
    ]
    
    holding_cost_data = [
        {"sku_code": "SKU001", "warehouse_code": "W01", "unit_holding_cost": 0.5},
        {"sku_code": "SKU001", "warehouse_code": "W02", "unit_holding_cost": 0.5},
        {"sku_code": "SKU001", "warehouse_code": "W03", "unit_holding_cost": 0.5},
        {"sku_code": "SKU002", "warehouse_code": "W01", "unit_holding_cost": 0.1},
        {"sku_code": "SKU002", "warehouse_code": "W02", "unit_holding_cost": 0.1},
        {"sku_code": "SKU002", "warehouse_code": "W03", "unit_holding_cost": 0.1},
        {"sku_code": "SKU003", "warehouse_code": "W01", "unit_holding_cost": 0.3},
        {"sku_code": "SKU003", "warehouse_code": "W02", "unit_holding_cost": 0.3},
        {"sku_code": "SKU003", "warehouse_code": "W03", "unit_holding_cost": 0.3},
        {"sku_code": "SKU004", "warehouse_code": "W01", "unit_holding_cost": 0.15},
        {"sku_code": "SKU004", "warehouse_code": "W02", "unit_holding_cost": 0.15},
        {"sku_code": "SKU004", "warehouse_code": "W03", "unit_holding_cost": 0.15},
        {"sku_code": "SKU005", "warehouse_code": "W01", "unit_holding_cost": 1.0},
        {"sku_code": "SKU005", "warehouse_code": "W02", "unit_holding_cost": 1.0},
        {"sku_code": "SKU005", "warehouse_code": "W03", "unit_holding_cost": 1.0},
        {"sku_code": "SKU006", "warehouse_code": "W01", "unit_holding_cost": 0.8},
        {"sku_code": "SKU006", "warehouse_code": "W02", "unit_holding_cost": 0.8},
        {"sku_code": "SKU006", "warehouse_code": "W03", "unit_holding_cost": 0.8},
    ]
    
    shortage_cost_data = [
        {"sku_code": "SKU001", "warehouse_code": "W01", "unit_shortage_cost": 20.0},
        {"sku_code": "SKU001", "warehouse_code": "W02", "unit_shortage_cost": 20.0},
        {"sku_code": "SKU001", "warehouse_code": "W03", "unit_shortage_cost": 20.0},
        {"sku_code": "SKU002", "warehouse_code": "W01", "unit_shortage_cost": 5.0},
        {"sku_code": "SKU002", "warehouse_code": "W02", "unit_shortage_cost": 5.0},
        {"sku_code": "SKU002", "warehouse_code": "W03", "unit_shortage_cost": 5.0},
        {"sku_code": "SKU003", "warehouse_code": "W01", "unit_shortage_cost": 15.0},
        {"sku_code": "SKU003", "warehouse_code": "W02", "unit_shortage_cost": 15.0},
        {"sku_code": "SKU003", "warehouse_code": "W03", "unit_shortage_cost": 15.0},
        {"sku_code": "SKU004", "warehouse_code": "W01", "unit_shortage_cost": 3.0},
        {"sku_code": "SKU004", "warehouse_code": "W02", "unit_shortage_cost": 3.0},
        {"sku_code": "SKU004", "warehouse_code": "W03", "unit_shortage_cost": 3.0},
        {"sku_code": "SKU005", "warehouse_code": "W01", "unit_shortage_cost": 30.0},
        {"sku_code": "SKU005", "warehouse_code": "W02", "unit_shortage_cost": 30.0},
        {"sku_code": "SKU005", "warehouse_code": "W03", "unit_shortage_cost": 30.0},
        {"sku_code": "SKU006", "warehouse_code": "W01", "unit_shortage_cost": 50.0},
        {"sku_code": "SKU006", "warehouse_code": "W02", "unit_shortage_cost": 50.0},
        {"sku_code": "SKU006", "warehouse_code": "W03", "unit_shortage_cost": 50.0},
    ]
    
    warehouse_capacity_data = [
        {"warehouse_code": "W01", "max_capacity": 3000},
        {"warehouse_code": "W02", "max_capacity": 2500},
        {"warehouse_code": "W03", "max_capacity": 2800},
    ]
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame(sku_master_data).to_excel(writer, sheet_name='SKU Master Data', index=False)
        pd.DataFrame(warehouse_master_data).to_excel(writer, sheet_name='Warehouse Master Data', index=False)
        pd.DataFrame(current_inventory_data).to_excel(writer, sheet_name='Current Inventory', index=False)
        pd.DataFrame(demand_forecast_data).to_excel(writer, sheet_name='Demand Forecast', index=False)
        pd.DataFrame(transport_cost_data).to_excel(writer, sheet_name='Transport Cost', index=False)
        pd.DataFrame(holding_cost_data).to_excel(writer, sheet_name='Holding Cost', index=False)
        pd.DataFrame(shortage_cost_data).to_excel(writer, sheet_name='Shortage Cost', index=False)
        pd.DataFrame(warehouse_capacity_data).to_excel(writer, sheet_name='Warehouse Capacity', index=False)
    
    output.seek(0)
    return output

def upload_data(token, excel_file):
    headers = {"Authorization": f"Bearer {token}"}
    
    files = {
        'file': ('demo_data.xlsx', excel_file.read(), 
                 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    }
    
    response = requests.post(
        f"{BASE_URL}/api/data/upload",
        files=files,
        headers=headers
    )
    
    if response.status_code == 200:
        print("✓ Data uploaded successfully")
        print(f"  Sheets processed: {response.json().get('sheets_processed', [])}")
    else:
        print(f"✗ Data upload failed: {response.text}")

def create_scenarios(token):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    scenarios = [
        {
            "name": "标准场景",
            "description": "默认参数配置，适用于一般业务情况",
            "target_service_level": 0.95,
            "transport_cost_coefficient": 1.0,
            "shortage_cost_coefficient": 1.0,
            "holding_cost_coefficient": 1.0,
            "min_transfer_quantity": 10,
            "max_transfer_quantity": 500,
            "solver_type": "SCIP",
            "solver_time_limit": 300,
            "solver_precision": 0.01,
            "solver_threads": 4,
            "enable_business_rules": True
        },
        {
            "name": "成本优先场景",
            "description": "降低运输成本系数，适合预算紧张时期",
            "target_service_level": 0.90,
            "transport_cost_coefficient": 1.5,
            "shortage_cost_coefficient": 1.0,
            "holding_cost_coefficient": 0.8,
            "min_transfer_quantity": 20,
            "max_transfer_quantity": 500,
            "solver_type": "SCIP",
            "solver_time_limit": 300,
            "solver_precision": 0.01,
            "solver_threads": 4,
            "enable_business_rules": True
        },
        {
            "name": "服务水平优先场景",
            "description": "提高服务水平和缺货惩罚，保证供应",
            "target_service_level": 0.98,
            "transport_cost_coefficient": 0.8,
            "shortage_cost_coefficient": 2.0,
            "holding_cost_coefficient": 1.0,
            "min_transfer_quantity": 5,
            "max_transfer_quantity": 1000,
            "solver_type": "SCIP",
            "solver_time_limit": 300,
            "solver_precision": 0.01,
            "solver_threads": 4,
            "enable_business_rules": True
        },
        {
            "name": "快速求解场景",
            "description": "降低精度要求，快速获得可行解",
            "target_service_level": 0.92,
            "transport_cost_coefficient": 1.0,
            "shortage_cost_coefficient": 1.0,
            "holding_cost_coefficient": 1.0,
            "min_transfer_quantity": 15,
            "max_transfer_quantity": 500,
            "solver_type": "SCIP",
            "solver_time_limit": 60,
            "solver_precision": 0.05,
            "solver_threads": 2,
            "enable_business_rules": True
        }
    ]
    
    for scenario in scenarios:
        print(f"\nCreating scenario: {scenario['name']}")
        response = requests.post(
            f"{BASE_URL}/api/scenarios",
            json=scenario,
            headers=headers
        )
        if response.status_code == 200:
            print(f"✓ Scenario created successfully")
        else:
            print(f"✗ Scenario creation failed: {response.text}")

if __name__ == "__main__":
    print("=" * 60)
    print("库存调拨助手 - 演示数据注入工具 v2")
    print("=" * 60)
    
    print("\n1. Logging in as admin...")
    token = login()
    
    if token:
        print("✓ Login successful")
        
        print("\n2. Creating Excel file with demo data...")
        excel_file = create_excel_data()
        print("✓ Excel file created")
        
        print("\n3. Uploading data to server...")
        upload_data(token, excel_file)
        
        print("\n4. Creating parameter scenarios...")
        create_scenarios(token)
        
        print("\n" + "=" * 60)
        print("✓ Demo data injection completed!")
        print("=" * 60)
        print("\n您现在可以登录系统使用以下功能：")
        print("- 查看完整的库存数据（6个SKU，3个仓库）")
        print("- 查看仓库健康度评分")
        print("- 使用4个预置参数场景")
        print("- 测试三种优化算法（基准成本、启发式、数学规划）")
        print("- 查看求解历史和调拨建议")
    else:
        print("✗ Login failed. Cannot inject data.")
