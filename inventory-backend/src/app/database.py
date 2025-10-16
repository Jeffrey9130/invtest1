from typing import Dict, List, Optional
from datetime import datetime
from app.models import (
    User, SKUMasterData, WarehouseMasterData, CurrentInventory,
    DemandForecast, TransportCost, HoldingCost, ShortageCost,
    WarehouseCapacity, ParameterScenario, SolveResult, UserRole
)
import hashlib

class InMemoryDatabase:
    def __init__(self):
        self.users: Dict[int, User] = {}
        self.user_id_counter = 1
        
        self.sku_master: Dict[str, SKUMasterData] = {}
        self.warehouse_master: Dict[str, WarehouseMasterData] = {}
        self.current_inventory: Dict[tuple, CurrentInventory] = {}
        self.demand_forecast: Dict[tuple, DemandForecast] = {}
        self.transport_cost: Dict[tuple, TransportCost] = {}
        self.holding_cost: Dict[tuple, HoldingCost] = {}
        self.shortage_cost: Dict[tuple, ShortageCost] = {}
        self.warehouse_capacity: Dict[str, WarehouseCapacity] = {}
        
        self.parameter_scenarios: Dict[int, ParameterScenario] = {}
        self.scenario_id_counter = 1
        
        self.solve_results: Dict[int, SolveResult] = {}
        self.result_id_counter = 1
        
        self._initialize_data()
    
    def _initialize_data(self):
        admin_password = hashlib.sha256("admin123".encode()).hexdigest()
        user_password = hashlib.sha256("user123".encode()).hexdigest()
        
        self.users[1] = User(
            id=1,
            email="admin@example.com",
            role=UserRole.ADMIN,
            hashed_password=admin_password
        )
        self.users[2] = User(
            id=2,
            email="user@example.com",
            role=UserRole.USER,
            hashed_password=user_password
        )
        self.user_id_counter = 3
        
        skus = [
            SKUMasterData(sku_code="SKU001", sku_name="Product A", sku_description="High demand product"),
            SKUMasterData(sku_code="SKU002", sku_name="Product B", sku_description="Medium demand product"),
            SKUMasterData(sku_code="SKU003", sku_name="Product C", sku_description="Low demand product"),
            SKUMasterData(sku_code="SKU004", sku_name="Product D", sku_description="Seasonal product"),
            SKUMasterData(sku_code="SKU005", sku_name="Product E", sku_description="New product"),
            SKUMasterData(sku_code="SKU006", sku_name="Product F", sku_description="Clearance product"),
        ]
        for sku in skus:
            self.sku_master[sku.sku_code] = sku
        
        warehouses = [
            WarehouseMasterData(
                warehouse_code="W01",
                warehouse_name="Beijing Warehouse",
                warehouse_type="central",
                warehouse_address="Beijing Chaoyang District",
                warehouse_location="北京",
                longitude=116.4074,
                latitude=39.9042
            ),
            WarehouseMasterData(
                warehouse_code="W02",
                warehouse_name="Shanghai Warehouse",
                warehouse_type="regional",
                warehouse_address="Shanghai Pudong District",
                warehouse_location="上海",
                longitude=121.4737,
                latitude=31.2304
            ),
            WarehouseMasterData(
                warehouse_code="W03",
                warehouse_name="Guangzhou Warehouse",
                warehouse_type="regional",
                warehouse_address="Guangzhou Tianhe District",
                warehouse_location="广州",
                longitude=113.2644,
                latitude=23.1291
            ),
        ]
        for wh in warehouses:
            self.warehouse_master[wh.warehouse_code] = wh
        
        inventories = [
            ("SKU001", "W01", 500),
            ("SKU001", "W02", 50),
            ("SKU001", "W03", 200),
            ("SKU002", "W01", 400),
            ("SKU002", "W02", 800),
            ("SKU002", "W03", 100),
            ("SKU003", "W01", 300),
            ("SKU003", "W02", 100),
            ("SKU003", "W03", 600),
            ("SKU004", "W01", 1000),
            ("SKU004", "W02", 800),
            ("SKU004", "W03", 900),
            ("SKU005", "W01", 200),
            ("SKU005", "W02", 180),
            ("SKU005", "W03", 150),
            ("SKU006", "W01", 100),
            ("SKU006", "W02", 150),
            ("SKU006", "W03", 100),
        ]
        for sku, wh, qty in inventories:
            self.current_inventory[(sku, wh)] = CurrentInventory(
                sku_code=sku,
                warehouse_code=wh,
                current_quantity=qty
            )
        
        demands = [
            ("SKU001", "W01", 300),
            ("SKU001", "W02", 250),
            ("SKU001", "W03", 200),
            ("SKU002", "W01", 400),
            ("SKU002", "W02", 300),
            ("SKU002", "W03", 350),
            ("SKU003", "W01", 280),
            ("SKU003", "W02", 320),
            ("SKU003", "W03", 250),
            ("SKU004", "W01", 800),
            ("SKU004", "W02", 700),
            ("SKU004", "W03", 750),
            ("SKU005", "W01", 200),
            ("SKU005", "W02", 180),
            ("SKU005", "W03", 150),
            ("SKU006", "W01", 100),
            ("SKU006", "W02", 80),
            ("SKU006", "W03", 60),
        ]
        for sku, wh, demand in demands:
            self.demand_forecast[(sku, wh)] = DemandForecast(
                sku_code=sku,
                warehouse_code=wh,
                expected_demand=demand,
                forecast_accuracy=0.85
            )
        
        transport_costs = [
            ("W01", "W02", 5.0),
            ("W01", "W03", 8.0),
            ("W02", "W01", 5.0),
            ("W02", "W03", 6.0),
            ("W03", "W01", 8.0),
            ("W03", "W02", 6.0),
        ]
        for from_wh, to_wh, cost in transport_costs:
            self.transport_cost[(from_wh, to_wh)] = TransportCost(
                from_warehouse=from_wh,
                to_warehouse=to_wh,
                unit_transport_cost=cost
            )
        
        holding_costs_data = {
            "SKU001": 0.5, "SKU002": 0.1, "SKU003": 0.3,
            "SKU004": 0.15, "SKU005": 1.0, "SKU006": 0.8
        }
        shortage_costs_data = {
            "SKU001": 20.0, "SKU002": 5.0, "SKU003": 15.0,
            "SKU004": 3.0, "SKU005": 30.0, "SKU006": 50.0
        }
        
        for sku in self.sku_master:
            for wh in self.warehouse_master:
                self.holding_cost[(sku, wh)] = HoldingCost(
                    sku_code=sku,
                    warehouse_code=wh,
                    unit_holding_cost=holding_costs_data.get(sku, 0.1)
                )
                self.shortage_cost[(sku, wh)] = ShortageCost(
                    sku_code=sku,
                    warehouse_code=wh,
                    unit_shortage_cost=shortage_costs_data.get(sku, 1.0)
                )
        
        capacities = [
            ("W01", 3000),
            ("W02", 2500),
            ("W03", 2800),
        ]
        for wh, cap in capacities:
            self.warehouse_capacity[wh] = WarehouseCapacity(
                warehouse_code=wh,
                max_capacity=cap
            )
        
        default_scenario = ParameterScenario(
            id=1,
            name="Default Scenario",
            description="Default parameter settings for inventory allocation",
            created_by=1,
            is_default=True,
            transport_cost_coefficient=1.0,
            holding_cost_coefficient=1.0,
            shortage_cost_coefficient=1.0,
            target_service_level=0.95,
            min_transfer_quantity=10,
            max_transfer_quantity=None,
            enable_business_rules=True,
            solver_type="SCIP",
            solver_time_limit=10,
            solver_threads=4,
            solver_precision=0.01
        )
        self.parameter_scenarios[1] = default_scenario
        self.scenario_id_counter = 2

db = InMemoryDatabase()
