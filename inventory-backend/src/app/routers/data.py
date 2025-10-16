from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import StreamingResponse
from app.models import User
from app.auth import get_current_user, get_current_admin
from app.database import db
import pandas as pd
import io
from datetime import datetime

router = APIRouter(prefix="/api/data", tags=["data"])

@router.get("/sku-master")
async def get_sku_master(current_user: User = Depends(get_current_user)):
    return {"data": [sku.model_dump() for sku in db.sku_master.values()]}

@router.get("/warehouse-master")
async def get_warehouse_master(current_user: User = Depends(get_current_user)):
    return {"data": [wh.model_dump() for wh in db.warehouse_master.values()]}

@router.get("/current-inventory")
async def get_current_inventory(current_user: User = Depends(get_current_user)):
    return {"data": [inv.model_dump() for inv in db.current_inventory.values()]}

@router.get("/demand-forecast")
async def get_demand_forecast(current_user: User = Depends(get_current_user)):
    return {"data": [demand.model_dump() for demand in db.demand_forecast.values()]}

@router.get("/transport-cost")
async def get_transport_cost(current_user: User = Depends(get_current_user)):
    return {"data": [cost.model_dump() for cost in db.transport_cost.values()]}

@router.get("/holding-cost")
async def get_holding_cost(current_user: User = Depends(get_current_user)):
    return {"data": [cost.model_dump() for cost in db.holding_cost.values()]}

@router.get("/shortage-cost")
async def get_shortage_cost(current_user: User = Depends(get_current_user)):
    return {"data": [cost.model_dump() for cost in db.shortage_cost.values()]}

@router.get("/warehouse-capacity")
async def get_warehouse_capacity(current_user: User = Depends(get_current_user)):
    return {"data": [cap.model_dump() for cap in db.warehouse_capacity.values()]}

@router.get("/download-template")
async def download_template():
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame(columns=["sku_code", "sku_name", "sku_description"]).to_excel(
            writer, sheet_name='SKU Master Data', index=False
        )
        pd.DataFrame(columns=[
            "warehouse_code", "warehouse_name", "warehouse_type", 
            "warehouse_address", "warehouse_location", "longitude", "latitude", "status"
        ]).to_excel(writer, sheet_name='Warehouse Master Data', index=False)
        pd.DataFrame(columns=["sku_code", "warehouse_code", "current_quantity"]).to_excel(
            writer, sheet_name='Current Inventory', index=False
        )
        pd.DataFrame(columns=["sku_code", "warehouse_code", "expected_demand", "forecast_accuracy"]).to_excel(
            writer, sheet_name='Demand Forecast', index=False
        )
        pd.DataFrame(columns=["from_warehouse", "to_warehouse", "unit_transport_cost"]).to_excel(
            writer, sheet_name='Transport Cost', index=False
        )
        pd.DataFrame(columns=["sku_code", "warehouse_code", "unit_holding_cost"]).to_excel(
            writer, sheet_name='Holding Cost', index=False
        )
        pd.DataFrame(columns=["sku_code", "warehouse_code", "unit_shortage_cost"]).to_excel(
            writer, sheet_name='Shortage Cost', index=False
        )
        pd.DataFrame(columns=["warehouse_code", "max_capacity"]).to_excel(
            writer, sheet_name='Warehouse Capacity', index=False
        )
    
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.read()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=data_template.xlsx"}
    )

@router.get("/export-all")
async def export_all_data(current_user: User = Depends(get_current_user)):
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame([sku.model_dump() for sku in db.sku_master.values()]).to_excel(
            writer, sheet_name='SKU Master Data', index=False
        )
        pd.DataFrame([wh.model_dump() for wh in db.warehouse_master.values()]).to_excel(
            writer, sheet_name='Warehouse Master Data', index=False
        )
        pd.DataFrame([inv.model_dump() for inv in db.current_inventory.values()]).to_excel(
            writer, sheet_name='Current Inventory', index=False
        )
        pd.DataFrame([demand.model_dump() for demand in db.demand_forecast.values()]).to_excel(
            writer, sheet_name='Demand Forecast', index=False
        )
        pd.DataFrame([cost.model_dump() for cost in db.transport_cost.values()]).to_excel(
            writer, sheet_name='Transport Cost', index=False
        )
        pd.DataFrame([cost.model_dump() for cost in db.holding_cost.values()]).to_excel(
            writer, sheet_name='Holding Cost', index=False
        )
        pd.DataFrame([cost.model_dump() for cost in db.shortage_cost.values()]).to_excel(
            writer, sheet_name='Shortage Cost', index=False
        )
        pd.DataFrame([cap.model_dump() for cap in db.warehouse_capacity.values()]).to_excel(
            writer, sheet_name='Warehouse Capacity', index=False
        )
    
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.read()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=inventory_data_{datetime.now().strftime('%Y%m%d')}.xlsx"}
    )

@router.post("/upload")
async def upload_data(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_admin)
):
    if not file.filename.endswith('.xlsx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File format error: Only .xlsx format Excel files are supported"
        )
    
    content = await file.read()
    
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds limit: File size is {len(content) / (1024*1024):.1f}MB, exceeds 10MB limit"
        )
    
    try:
        excel_file = pd.ExcelFile(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File format error: {str(e)}"
        )
    
    sheet_mappings = {
        'SKU Master Data': 'sku_master',
        'Warehouse Master Data': 'warehouse_master',
        'Current Inventory': 'current_inventory',
        'Demand Forecast': 'demand_forecast',
        'Transport Cost': 'transport_cost',
        'Holding Cost': 'holding_cost',
        'Shortage Cost': 'shortage_cost',
        'Warehouse Capacity': 'warehouse_capacity'
    }
    
    loaded_data = {}
    
    for sheet_name, data_type in sheet_mappings.items():
        if sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            loaded_data[data_type] = df
    
    from app.models import (
        SKUMasterData, WarehouseMasterData, CurrentInventory,
        DemandForecast, TransportCost, HoldingCost, ShortageCost,
        WarehouseCapacity
    )
    
    if 'sku_master' in loaded_data:
        db.sku_master.clear()
        for _, row in loaded_data['sku_master'].iterrows():
            sku = SKUMasterData(
                sku_code=row['sku_code'],
                sku_name=row['sku_name'],
                sku_description=row.get('sku_description', '')
            )
            db.sku_master[sku.sku_code] = sku
    
    if 'warehouse_master' in loaded_data:
        db.warehouse_master.clear()
        for _, row in loaded_data['warehouse_master'].iterrows():
            wh = WarehouseMasterData(
                warehouse_code=row['warehouse_code'],
                warehouse_name=row['warehouse_name'],
                warehouse_type=row['warehouse_type'],
                warehouse_address=row['warehouse_address'],
                warehouse_location=row['warehouse_location'],
                longitude=float(row['longitude']),
                latitude=float(row['latitude']),
                status=row.get('status', 'active')
            )
            db.warehouse_master[wh.warehouse_code] = wh
    
    if 'current_inventory' in loaded_data:
        db.current_inventory.clear()
        for _, row in loaded_data['current_inventory'].iterrows():
            inv = CurrentInventory(
                sku_code=row['sku_code'],
                warehouse_code=row['warehouse_code'],
                current_quantity=int(row['current_quantity'])
            )
            db.current_inventory[(inv.sku_code, inv.warehouse_code)] = inv
    
    if 'demand_forecast' in loaded_data:
        db.demand_forecast.clear()
        for _, row in loaded_data['demand_forecast'].iterrows():
            demand = DemandForecast(
                sku_code=row['sku_code'],
                warehouse_code=row['warehouse_code'],
                expected_demand=int(row['expected_demand']),
                forecast_accuracy=row.get('forecast_accuracy', None)
            )
            db.demand_forecast[(demand.sku_code, demand.warehouse_code)] = demand
    
    if 'transport_cost' in loaded_data:
        db.transport_cost.clear()
        for _, row in loaded_data['transport_cost'].iterrows():
            cost = TransportCost(
                from_warehouse=row['from_warehouse'],
                to_warehouse=row['to_warehouse'],
                unit_transport_cost=float(row['unit_transport_cost'])
            )
            db.transport_cost[(cost.from_warehouse, cost.to_warehouse)] = cost
    
    if 'holding_cost' in loaded_data:
        db.holding_cost.clear()
        for _, row in loaded_data['holding_cost'].iterrows():
            cost = HoldingCost(
                sku_code=row['sku_code'],
                warehouse_code=row['warehouse_code'],
                unit_holding_cost=float(row['unit_holding_cost'])
            )
            db.holding_cost[(cost.sku_code, cost.warehouse_code)] = cost
    
    if 'shortage_cost' in loaded_data:
        db.shortage_cost.clear()
        for _, row in loaded_data['shortage_cost'].iterrows():
            cost = ShortageCost(
                sku_code=row['sku_code'],
                warehouse_code=row['warehouse_code'],
                unit_shortage_cost=float(row['unit_shortage_cost'])
            )
            db.shortage_cost[(cost.sku_code, cost.warehouse_code)] = cost
    
    if 'warehouse_capacity' in loaded_data:
        db.warehouse_capacity.clear()
        for _, row in loaded_data['warehouse_capacity'].iterrows():
            cap = WarehouseCapacity(
                warehouse_code=row['warehouse_code'],
                max_capacity=int(row['max_capacity'])
            )
            db.warehouse_capacity[cap.warehouse_code] = cap
    
    return {
        "message": "Data uploaded successfully",
        "sheets_processed": list(loaded_data.keys())
    }
