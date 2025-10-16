from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from app.models import User, SolveRequest, SolveResult
from app.auth import get_current_user
from app.database import db
from app.engines.baseline import calculate_baseline_cost
from app.engines.heuristic import calculate_heuristic_solution
from app.engines.milp import calculate_milp_solution
import time
import os

router = APIRouter(prefix="/api/solve", tags=["solve"])

@router.post("/execute", response_model=dict)
async def execute_solve(
    request: SolveRequest,
    current_user: User = Depends(get_current_user)
):
    scenario = db.parameter_scenarios.get(request.scenario_id)
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    start_time = time.time()
    
    try:
        if request.algorithm == "baseline":
            result = calculate_baseline_cost(scenario)
        elif request.algorithm == "heuristic":
            result = calculate_heuristic_solution(scenario)
        elif request.algorithm == "milp":
            result_id = db.result_id_counter
            result = calculate_milp_solution(scenario, result_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid algorithm"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Solve failed: {str(e)}"
        )
    
    execution_time = time.time() - start_time
    
    result_id = db.result_id_counter
    db.result_id_counter += 1
    
    solve_result = SolveResult(
        id=result_id,
        algorithm=request.algorithm,
        scenario_id=request.scenario_id,
        user_id=current_user.id,
        total_cost=result["total_cost"],
        transport_cost=result["transport_cost"],
        shortage_cost=result["shortage_cost"],
        holding_cost=result["holding_cost"],
        service_level=result["service_level"],
        execution_time=execution_time,
        transfer_plans=result["transfer_plans"],
        warehouse_shortages=result["warehouse_shortages"],
        sku_service_levels=result["sku_service_levels"],
        model_file_lp=result.get("model_file_lp"),
        model_file_mps=result.get("model_file_mps")
    )
    
    db.solve_results[result_id] = solve_result
    
    return {
        "message": "Solve completed successfully",
        "result_id": result_id,
        "result": solve_result.model_dump()
    }

@router.get("/history", response_model=list)
async def get_solve_history(current_user: User = Depends(get_current_user)):
    return [result.model_dump() for result in db.solve_results.values()]

@router.get("/history/{result_id}", response_model=dict)
async def get_solve_result(
    result_id: int,
    current_user: User = Depends(get_current_user)
):
    result = db.solve_results.get(result_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Result not found"
        )
    return result.model_dump()

@router.get("/history/{result_id}/model/{format}")
async def download_model_file(
    result_id: int,
    format: str,
    current_user: User = Depends(get_current_user)
):
    result = db.solve_results.get(result_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Result not found"
        )
    
    if result.algorithm != "milp":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Model files are only available for MILP algorithm"
        )
    
    if format == "lp":
        file_path = result.model_file_lp
    elif format == "mps":
        file_path = result.model_file_mps
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid format. Use 'lp' or 'mps'"
        )
    
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Model file not found"
        )
    
    return FileResponse(
        file_path,
        media_type="text/plain",
        filename=os.path.basename(file_path)
    )
