from typing import Dict, List, Tuple, Optional
from app.models import TransferPlan, ParameterScenario
from app.database import db
from ortools.linear_solver import pywraplp
import os

def save_model_files(solver, history_id: int) -> Tuple[Optional[str], Optional[str]]:
    os.makedirs("/tmp/models", exist_ok=True)
    
    lp_path = f"/tmp/models/model_{history_id}.lp"
    mps_path = f"/tmp/models/model_{history_id}.mps"
    
    try:
        with open(lp_path, 'w') as f:
            f.write(solver.ExportModelAsLpFormat(False))
        
        with open(mps_path, 'w') as f:
            f.write(solver.ExportModelAsMpsFormat(False, False))
        
        return lp_path, mps_path
    except Exception as e:
        print(f"Error saving model files: {e}")
        return None, None

def calculate_milp_solution(scenario: ParameterScenario, history_id: int) -> Dict:
    solver = pywraplp.Solver.CreateSolver('SCIP')
    if not solver:
        raise Exception("SCIP solver not available")
    
    skus = list(db.sku_master.keys())
    warehouses = list(db.warehouse_master.keys())
    
    BIG_M = 100000
    
    transfer_qty = {}
    is_transfer = {}
    ending_inventory = {}
    shortage_qty = {}
    
    for s in skus:
        for i in warehouses:
            for j in warehouses:
                if i != j:
                    transfer_qty[(s, i, j)] = solver.IntVar(0, BIG_M, f'transfer_{s}_{i}_{j}')
                    is_transfer[(s, i, j)] = solver.BoolVar(f'is_transfer_{s}_{i}_{j}')
    
    for s in skus:
        for w in warehouses:
            ending_inventory[(s, w)] = solver.IntVar(0, BIG_M, f'ending_inv_{s}_{w}')
            shortage_qty[(s, w)] = solver.IntVar(0, BIG_M, f'shortage_{s}_{w}')
    
    transport_cost_expr = solver.Sum([
        transfer_qty[(s, i, j)] * 
        db.transport_cost.get((i, j), type('obj', (), {'unit_transport_cost': 0})).unit_transport_cost * 
        scenario.transport_cost_coefficient
        for s in skus
        for i in warehouses
        for j in warehouses
        if i != j and (i, j) in db.transport_cost
    ])
    
    shortage_cost_expr = solver.Sum([
        shortage_qty[(s, w)] * 
        db.shortage_cost.get((s, w), type('obj', (), {'unit_shortage_cost': 1.0})).unit_shortage_cost * 
        scenario.shortage_cost_coefficient
        for s in skus
        for w in warehouses
    ])
    
    holding_cost_expr = solver.Sum([
        ending_inventory[(s, w)] * 
        db.holding_cost.get((s, w), type('obj', (), {'unit_holding_cost': 0.1})).unit_holding_cost * 
        scenario.holding_cost_coefficient
        for s in skus
        for w in warehouses
    ])
    
    solver.Minimize(transport_cost_expr + shortage_cost_expr + holding_cost_expr)
    
    for s in skus:
        for w in warehouses:
            current_inv = db.current_inventory.get((s, w))
            current_qty = current_inv.current_quantity if current_inv else 0
            
            demand_item = db.demand_forecast.get((s, w))
            demand = demand_item.expected_demand if demand_item else 0
            
            inflow = solver.Sum([transfer_qty[(s, i, w)] for i in warehouses if i != w])
            outflow = solver.Sum([transfer_qty[(s, w, j)] for j in warehouses if j != w])
            
            # So: ending_inv = current + inflow - outflow - (demand - shortage)
            solver.Add(ending_inventory[(s, w)] + demand == 
                      current_qty + inflow - outflow + shortage_qty[(s, w)])
    
    for s in skus:
        for w in warehouses:
            demand_item = db.demand_forecast.get((s, w))
            demand = demand_item.expected_demand if demand_item else 0
            
            max_shortage = demand * (1 - scenario.target_service_level)
            solver.Add(shortage_qty[(s, w)] <= max_shortage)
    
    for w in warehouses:
        capacity_item = db.warehouse_capacity.get(w)
        if capacity_item:
            solver.Add(solver.Sum([ending_inventory[(s, w)] for s in skus]) <= capacity_item.max_capacity)
    
    if scenario.min_transfer_quantity and scenario.min_transfer_quantity > 0:
        for s in skus:
            for i in warehouses:
                for j in warehouses:
                    if i != j:
                        solver.Add(transfer_qty[(s, i, j)] >= scenario.min_transfer_quantity * is_transfer[(s, i, j)])
                        solver.Add(transfer_qty[(s, i, j)] <= BIG_M * is_transfer[(s, i, j)])
    
    lp_file, mps_file = save_model_files(solver, history_id)
    
    solver.SetTimeLimit(scenario.solver_time_limit * 1000)
    
    status = solver.Solve()
    
    if status not in [pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE]:
        raise Exception(f"No feasible solution found. Status: {status}")
    
    transfer_plans = []
    for s in skus:
        for i in warehouses:
            for j in warehouses:
                if i != j:
                    qty = transfer_qty[(s, i, j)].solution_value()
                    if qty > 0.5:
                        transport_cost_item = db.transport_cost.get((i, j))
                        unit_cost = transport_cost_item.unit_transport_cost if transport_cost_item else 0
                        
                        transfer_plans.append(TransferPlan(
                            sku_code=s,
                            from_warehouse=i,
                            to_warehouse=j,
                            transfer_quantity=int(qty),
                            transport_cost=qty * unit_cost * scenario.transport_cost_coefficient
                        ))
    
    warehouse_shortages = {}
    sku_service_levels = {}
    total_demand = 0
    total_fulfilled = 0
    
    for s in skus:
        for w in warehouses:
            demand_item = db.demand_forecast.get((s, w))
            if not demand_item:
                continue
            
            demand = demand_item.expected_demand
            shortage = shortage_qty[(s, w)].solution_value()
            
            total_demand += demand
            total_fulfilled += (demand - shortage)
            
            if shortage > 0.5:
                if w not in warehouse_shortages:
                    warehouse_shortages[w] = {}
                
                shortage_cost_item = db.shortage_cost.get((s, w))
                unit_shortage_cost = shortage_cost_item.unit_shortage_cost if shortage_cost_item else 1.0
                
                warehouse_shortages[w][s] = {
                    "shortage_quantity": int(shortage),
                    "shortage_cost": shortage * unit_shortage_cost * scenario.shortage_cost_coefficient
                }
            
            sku_key = f"{s}@{w}"
            if demand > 0:
                service_level = (demand - shortage) / demand
            else:
                service_level = 1.0
            sku_service_levels[sku_key] = service_level
    
    overall_service_level = total_fulfilled / total_demand if total_demand > 0 else 1.0
    
    return {
        "total_cost": solver.Objective().Value(),
        "transport_cost": sum(plan.transport_cost for plan in transfer_plans),
        "shortage_cost": sum(
            shortage_qty[(s, w)].solution_value() * 
            db.shortage_cost.get((s, w), type('obj', (), {'unit_shortage_cost': 1.0})).unit_shortage_cost * 
            scenario.shortage_cost_coefficient
            for s in skus for w in warehouses
        ),
        "holding_cost": sum(
            ending_inventory[(s, w)].solution_value() * 
            db.holding_cost.get((s, w), type('obj', (), {'unit_holding_cost': 0.1})).unit_holding_cost * 
            scenario.holding_cost_coefficient
            for s in skus for w in warehouses
        ),
        "service_level": overall_service_level,
        "transfer_plans": [plan.model_dump() for plan in transfer_plans],
        "warehouse_shortages": warehouse_shortages,
        "sku_service_levels": sku_service_levels,
        "model_file_lp": lp_file,
        "model_file_mps": mps_file
    }
