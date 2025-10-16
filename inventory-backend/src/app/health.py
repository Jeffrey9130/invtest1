from typing import List
from app.models import WarehouseHealth
from app.database import db

def calculate_warehouse_health() -> List[WarehouseHealth]:
    health_results = []
    
    for wh_code, wh_data in db.warehouse_master.items():
        total_inventory = 0
        total_demand = 0
        sku_count = 0
        risk_sku_count = 0
        fulfillment_rates = []
        
        for (sku, wh), inv in db.current_inventory.items():
            if wh != wh_code:
                continue
            
            demand_item = db.demand_forecast.get((sku, wh))
            if not demand_item:
                continue
            
            demand = demand_item.expected_demand
            current_qty = inv.current_quantity
            
            total_inventory += current_qty
            total_demand += demand
            sku_count += 1
            
            if demand > 0:
                fulfillment_rate = current_qty / demand
                fulfillment_rates.append(fulfillment_rate)
                
                if fulfillment_rate < 1.0:
                    risk_sku_count += 1
            else:
                fulfillment_rates.append(1.0)
        
        is_empty = total_inventory == 0
        is_idle = total_demand == 0
        
        if is_empty and total_demand > 0:
            health_score = 0.0
            status = "danger"
            risk_sku_ratio_score = 0.0
            avg_fulfillment_score = 0.0
            capacity_utilization_score = 10.0
        elif is_idle:
            health_score = 100.0
            status = "normal"
            risk_sku_ratio_score = 40.0
            avg_fulfillment_score = 50.0
            capacity_utilization_score = 10.0
        else:
            if sku_count > 0:
                risk_ratio = risk_sku_count / sku_count
                risk_sku_ratio_score = (1 - risk_ratio) * 100 * 0.4
            else:
                risk_sku_ratio_score = 40.0
            
            if fulfillment_rates:
                avg_fulfillment_rate = sum(fulfillment_rates) / len(fulfillment_rates)
                avg_fulfillment_score = min(avg_fulfillment_rate, 1.0) * 100 * 0.5
            else:
                avg_fulfillment_rate = 1.0
                avg_fulfillment_score = 50.0
            
            capacity_item = db.warehouse_capacity.get(wh_code)
            if capacity_item and capacity_item.max_capacity > 0:
                utilization = total_inventory / capacity_item.max_capacity
                
                if utilization <= 0.8:
                    capacity_utilization_score = 100 * 0.1
                elif utilization <= 0.95:
                    capacity_utilization_score = ((0.95 - utilization) / 0.15) * 100 * 0.1
                else:
                    capacity_utilization_score = 0.0
            else:
                utilization = 0.0
                capacity_utilization_score = 10.0
            
            health_score = risk_sku_ratio_score + avg_fulfillment_score + capacity_utilization_score
            
            if health_score > 80:
                status = "normal"
            elif health_score >= 60:
                status = "warning"
            else:
                status = "danger"
        
        capacity_item = db.warehouse_capacity.get(wh_code)
        max_capacity = capacity_item.max_capacity if capacity_item else 0
        capacity_utilization = total_inventory / max_capacity if max_capacity > 0 else 0.0
        avg_fulfillment_rate = sum(fulfillment_rates) / len(fulfillment_rates) if fulfillment_rates else 0.0
        
        health_results.append(WarehouseHealth(
            warehouse_code=wh_code,
            warehouse_name=wh_data.warehouse_name,
            health_score=health_score,
            status=status,
            risk_sku_ratio_score=risk_sku_ratio_score,
            avg_fulfillment_score=avg_fulfillment_score,
            capacity_utilization_score=capacity_utilization_score,
            risk_sku_count=risk_sku_count,
            total_sku_count=sku_count,
            avg_fulfillment_rate=avg_fulfillment_rate,
            capacity_utilization=capacity_utilization,
            current_inventory=total_inventory,
            total_demand=total_demand,
            max_capacity=max_capacity,
            is_empty=is_empty,
            is_idle=is_idle
        ))
    
    return health_results
