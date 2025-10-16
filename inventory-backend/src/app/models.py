from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

class User(BaseModel):
    id: int
    email: str
    phone: Optional[str] = None
    role: UserRole
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    email: str
    phone: Optional[str] = None
    password: str
    role: UserRole = UserRole.USER

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class SKUMasterData(BaseModel):
    sku_code: str
    sku_name: str
    sku_description: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WarehouseMasterData(BaseModel):
    warehouse_code: str
    warehouse_name: str
    warehouse_type: str
    warehouse_address: str
    warehouse_location: str
    longitude: float
    latitude: float
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class CurrentInventory(BaseModel):
    sku_code: str
    warehouse_code: str
    current_quantity: int
    last_counted_at: datetime = Field(default_factory=datetime.utcnow)

class DemandForecast(BaseModel):
    sku_code: str
    warehouse_code: str
    expected_demand: int
    forecast_accuracy: Optional[float] = None

class TransportCost(BaseModel):
    from_warehouse: str
    to_warehouse: str
    unit_transport_cost: float
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class HoldingCost(BaseModel):
    sku_code: str
    warehouse_code: str
    unit_holding_cost: float = 0.1
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ShortageCost(BaseModel):
    sku_code: str
    warehouse_code: str
    unit_shortage_cost: float = 1.0
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WarehouseCapacity(BaseModel):
    warehouse_code: str
    max_capacity: int
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ParameterScenario(BaseModel):
    id: int
    name: str
    description: str
    created_by: int
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_default: bool = False
    transport_cost_coefficient: float = 1.0
    holding_cost_coefficient: float = 1.0
    shortage_cost_coefficient: float = 1.0
    target_service_level: float = 0.95
    min_transfer_quantity: int = 10
    max_transfer_quantity: Optional[int] = None
    enable_business_rules: bool = True
    solver_type: Optional[str] = None
    solver_time_limit: int = 10
    solver_threads: int = 4
    solver_precision: float = 0.01

class ParameterScenarioCreate(BaseModel):
    name: str
    description: str
    transport_cost_coefficient: float = 1.0
    holding_cost_coefficient: float = 1.0
    shortage_cost_coefficient: float = 1.0
    target_service_level: float = 0.95
    min_transfer_quantity: int = 10
    max_transfer_quantity: Optional[int] = None
    enable_business_rules: bool = True
    solver_type: Optional[str] = None
    solver_time_limit: int = 10
    solver_threads: int = 4
    solver_precision: float = 0.01

class SolveRequest(BaseModel):
    algorithm: Literal["baseline", "heuristic", "milp"]
    scenario_id: int

class TransferPlan(BaseModel):
    sku_code: str
    from_warehouse: str
    to_warehouse: str
    transfer_quantity: int
    transport_cost: float

class SolveResult(BaseModel):
    id: int
    algorithm: str
    scenario_id: int
    user_id: int
    total_cost: float
    transport_cost: float
    shortage_cost: float
    holding_cost: float
    service_level: float
    execution_time: float
    transfer_plans: list[TransferPlan]
    warehouse_shortages: dict
    sku_service_levels: dict
    model_file_lp: Optional[str] = None
    model_file_mps: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class WarehouseHealth(BaseModel):
    warehouse_code: str
    warehouse_name: str
    health_score: float
    status: Literal["normal", "warning", "danger"]
    risk_sku_ratio_score: float
    avg_fulfillment_score: float
    capacity_utilization_score: float
    risk_sku_count: int
    total_sku_count: int
    avg_fulfillment_rate: float
    capacity_utilization: float
    current_inventory: int
    total_demand: int
    max_capacity: int
    is_empty: bool = False
    is_idle: bool = False
