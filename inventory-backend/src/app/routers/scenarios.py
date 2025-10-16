from fastapi import APIRouter, Depends, HTTPException, status
from app.models import User, ParameterScenario, ParameterScenarioCreate
from app.auth import get_current_user, get_current_admin
from app.database import db

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])

@router.get("/", response_model=list)
async def get_all_scenarios(current_user: User = Depends(get_current_user)):
    return [scenario.model_dump() for scenario in db.parameter_scenarios.values()]

@router.get("/{scenario_id}", response_model=dict)
async def get_scenario(scenario_id: int, current_user: User = Depends(get_current_user)):
    scenario = db.parameter_scenarios.get(scenario_id)
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    return scenario.model_dump()

@router.post("/", response_model=dict)
async def create_scenario(
    scenario_data: ParameterScenarioCreate,
    current_user: User = Depends(get_current_admin)
):
    scenario_id = db.scenario_id_counter
    db.scenario_id_counter += 1
    
    scenario = ParameterScenario(
        id=scenario_id,
        name=scenario_data.name,
        description=scenario_data.description,
        created_by=current_user.id,
        transport_cost_coefficient=scenario_data.transport_cost_coefficient,
        holding_cost_coefficient=scenario_data.holding_cost_coefficient,
        shortage_cost_coefficient=scenario_data.shortage_cost_coefficient,
        target_service_level=scenario_data.target_service_level,
        min_transfer_quantity=scenario_data.min_transfer_quantity,
        max_transfer_quantity=scenario_data.max_transfer_quantity,
        enable_business_rules=scenario_data.enable_business_rules,
        solver_type=scenario_data.solver_type,
        solver_time_limit=scenario_data.solver_time_limit,
        solver_threads=scenario_data.solver_threads,
        solver_precision=scenario_data.solver_precision
    )
    
    db.parameter_scenarios[scenario_id] = scenario
    
    return {"message": "Scenario created successfully", "scenario_id": scenario_id}

@router.put("/{scenario_id}", response_model=dict)
async def update_scenario(
    scenario_id: int,
    scenario_data: ParameterScenarioCreate,
    current_user: User = Depends(get_current_admin)
):
    if scenario_id not in db.parameter_scenarios:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    scenario = db.parameter_scenarios[scenario_id]
    scenario.name = scenario_data.name
    scenario.description = scenario_data.description
    scenario.transport_cost_coefficient = scenario_data.transport_cost_coefficient
    scenario.holding_cost_coefficient = scenario_data.holding_cost_coefficient
    scenario.shortage_cost_coefficient = scenario_data.shortage_cost_coefficient
    scenario.target_service_level = scenario_data.target_service_level
    scenario.min_transfer_quantity = scenario_data.min_transfer_quantity
    scenario.max_transfer_quantity = scenario_data.max_transfer_quantity
    scenario.enable_business_rules = scenario_data.enable_business_rules
    scenario.solver_type = scenario_data.solver_type
    scenario.solver_time_limit = scenario_data.solver_time_limit
    scenario.solver_threads = scenario_data.solver_threads
    scenario.solver_precision = scenario_data.solver_precision
    
    return {"message": "Scenario updated successfully"}

@router.delete("/{scenario_id}", response_model=dict)
async def delete_scenario(
    scenario_id: int,
    current_user: User = Depends(get_current_admin)
):
    scenario = db.parameter_scenarios.get(scenario_id)
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    if scenario.is_default:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete default scenario"
        )
    
    del db.parameter_scenarios[scenario_id]
    
    return {"message": "Scenario deleted successfully"}

@router.post("/{scenario_id}/set-default", response_model=dict)
async def set_default_scenario(
    scenario_id: int,
    current_user: User = Depends(get_current_admin)
):
    if scenario_id not in db.parameter_scenarios:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    for scenario in db.parameter_scenarios.values():
        scenario.is_default = False
    
    db.parameter_scenarios[scenario_id].is_default = True
    
    return {"message": "Default scenario updated successfully"}
