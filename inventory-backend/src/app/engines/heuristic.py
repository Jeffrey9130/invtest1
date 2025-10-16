from typing import Dict, List, Tuple
from app.models import TransferPlan, ParameterScenario
from app.database import db
import copy

def calculate_heuristic_solution(scenario: ParameterScenario) -> Dict:
    surplus_inventory = {}
    deficit_inventory = {}
    
    for (sku, wh), inventory in db.current_inventory.items():
        demand_key = (sku, wh)
        demand_item = db.demand_forecast.get(demand_key)
        
        if not demand_item:
            continue
        
        demand = demand_item.expected_demand
        current_qty = inventory.current_quantity
        
        available_for_transfer = max(0, current_qty - demand * (1 - scenario.target_service_level))
        shortage = max(0, demand - current_qty)
        
        if available_for_transfer > 0:
            if sku not in surplus_inventory:
                surplus_inventory[sku] = {}
            surplus_inventory[sku][wh] = available_for_transfer
        
        if shortage > 0:
            if sku not in deficit_inventory:
                deficit_inventory[sku] = {}
            deficit_inventory[sku][wh] = shortage
    
    transfer_opportunities = []
    
    for sku in surplus_inventory:
        if sku not in deficit_inventory:
            continue
        
        for from_wh, available_qty in surplus_inventory[sku].items():
            for to_wh, needed_qty in deficit_inventory[sku].items():
                if from_wh == to_wh:
                    continue
                
                transport_cost_item = db.transport_cost.get((from_wh, to_wh))
                if not transport_cost_item:
                    continue
                
                unit_transport_cost = transport_cost_item.unit_transport_cost * scenario.transport_cost_coefficient
                
                shortage_cost_item = db.shortage_cost.get((sku, to_wh))
                unit_shortage_cost = shortage_cost_item.unit_shortage_cost if shortage_cost_item else 1.0
                
                demand_item = db.demand_forecast.get((sku, to_wh))
                demand = demand_item.expected_demand if demand_item else 1
                
                urgency = (needed_qty / demand) * unit_shortage_cost * scenario.shortage_cost_coefficient
                
                priority_score = unit_transport_cost - urgency
                
                transfer_opportunities.append({
                    "sku": sku,
                    "from_warehouse": from_wh,
                    "to_warehouse": to_wh,
                    "priority": priority_score,
                    "unit_transport_cost": unit_transport_cost
                })
    
    transfer_opportunities.sort(key=lambda x: x["priority"])
    
    current_surplus = copy.deepcopy(surplus_inventory)
    current_deficit = copy.deepcopy(deficit_inventory)
    transfer_plans = []
    
    for opp in transfer_opportunities:
        sku = opp["sku"]
        from_wh = opp["from_warehouse"]
        to_wh = opp["to_warehouse"]
        
        available = current_surplus.get(sku, {}).get(from_wh, 0)
        needed = current_deficit.get(sku, {}).get(to_wh, 0)
        
        max_transfer = scenario.max_transfer_quantity if scenario.max_transfer_quantity else float('inf')
        transfer_qty = min(available, needed, max_transfer)
        
        if transfer_qty >= scenario.min_transfer_quantity:
            transfer_plans.append(TransferPlan(
                sku_code=sku,
                from_warehouse=from_wh,
                to_warehouse=to_wh,
                transfer_quantity=int(transfer_qty),
                transport_cost=transfer_qty * opp["unit_transport_cost"]
            ))
            
            current_surplus[sku][from_wh] -= transfer_qty
            current_deficit[sku][to_wh] -= transfer_qty
    
    simulated_inventory = {}
    for (sku, wh), inv in db.current_inventory.items():
        simulated_inventory[(sku, wh)] = inv.current_quantity
    
    for plan in transfer_plans:
        simulated_inventory[(plan.sku_code, plan.from_warehouse)] -= plan.transfer_quantity
        simulated_inventory[(plan.sku_code, plan.to_warehouse)] += plan.transfer_quantity
    
    total_transport_cost = sum(plan.transport_cost for plan in transfer_plans)
    total_shortage_cost = 0.0
    total_holding_cost = 0.0
    warehouse_shortages = {}
    sku_service_levels = {}
    
    total_demand = 0
    total_fulfilled = 0
    
    for (sku, wh), demand_item in db.demand_forecast.items():
        demand = demand_item.expected_demand
        current_qty = simulated_inventory.get((sku, wh), 0)
        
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
        "total_cost": total_transport_cost + total_shortage_cost + total_holding_cost,
        "transport_cost": total_transport_cost,
        "shortage_cost": total_shortage_cost,
        "holding_cost": total_holding_cost,
        "service_level": overall_service_level,
        "transfer_plans": [plan.model_dump() for plan in transfer_plans],
        "warehouse_shortages": warehouse_shortages,
        "sku_service_levels": sku_service_levels
    }
