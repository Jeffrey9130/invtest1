from typing import Dict, List
from app.models import TransferPlan, ParameterScenario
from app.database import db

def calculate_baseline_cost(scenario: ParameterScenario) -> Dict:
    total_shortage_cost = 0.0
    total_holding_cost = 0.0
    warehouse_shortages = {}
    sku_service_levels = {}
    
    total_demand = 0
    total_fulfilled = 0
    
    for (sku, wh), inventory in db.current_inventory.items():
        demand_key = (sku, wh)
        demand_item = db.demand_forecast.get(demand_key)
        
        if not demand_item:
            continue
        
        demand = demand_item.expected_demand
        current_qty = inventory.current_quantity
        
        total_demand += demand
        
        shortage_cost_item = db.shortage_cost.get((sku, wh))
        holding_cost_item = db.holding_cost.get((sku, wh))
        
        unit_shortage_cost = shortage_cost_item.unit_shortage_cost if shortage_cost_item else 1.0
        unit_holding_cost = holding_cost_item.unit_holding_cost if holding_cost_item else 0.1
        
        if current_qty < demand:
            shortage_qty = demand - current_qty
            shortage_cost = shortage_qty * unit_shortage_cost * scenario.shortage_cost_coefficient
            total_shortage_cost += shortage_cost
            
            if wh not in warehouse_shortages:
                warehouse_shortages[wh] = {}
            warehouse_shortages[wh][sku] = {
                "shortage_quantity": shortage_qty,
                "shortage_cost": shortage_cost
            }
            
            total_fulfilled += current_qty
            ending_inventory = 0
        else:
            total_fulfilled += demand
            ending_inventory = current_qty - demand
        
        holding_cost = ending_inventory * unit_holding_cost * scenario.holding_cost_coefficient
        total_holding_cost += holding_cost
        
        sku_key = f"{sku}@{wh}"
        if demand > 0:
            service_level = min(current_qty, demand) / demand
        else:
            service_level = 1.0
        sku_service_levels[sku_key] = service_level
    
    overall_service_level = total_fulfilled / total_demand if total_demand > 0 else 1.0
    
    return {
        "total_cost": total_shortage_cost + total_holding_cost,
        "transport_cost": 0.0,
        "shortage_cost": total_shortage_cost,
        "holding_cost": total_holding_cost,
        "service_level": overall_service_level,
        "transfer_plans": [],
        "warehouse_shortages": warehouse_shortages,
        "sku_service_levels": sku_service_levels
    }
