# Inventory Allocation Assistant - Features Documentation

## Overview

This system provides comprehensive inventory management and optimization capabilities for multi-warehouse operations. It includes data management, health monitoring, and three distinct optimization algorithms.

## Core Features

### 1. Authentication & Authorization

#### User Roles
- **Admin Role**: Full system access including data modification, parameter configuration, and user management
- **User Role**: Read-only access to data, ability to execute optimization algorithms using saved scenarios

#### Features
- JWT-based authentication
- Secure password storage (SHA256 hashing)
- Persistent login sessions
- Automatic token refresh
- Role-based UI element visibility

#### Default Accounts
```
Admin: admin@example.com / admin123
User:  user@example.com / user123
```

### 2. Warehouse Health Monitoring

#### Health Score Calculation

The system calculates a comprehensive health score for each warehouse using three weighted components:

**Formula:**
```
Health Score = Risk SKU Ratio Score (40%) + Average Fulfillment Score (50%) + Capacity Utilization Score (10%)
```

**Component Calculations:**

1. **Risk SKU Ratio Score (40%)**
   - Measures the proportion of SKUs with insufficient inventory
   - Formula: `(1 - Risk SKU Count / Total SKU Count) × 100 × 40%`
   - Risk SKU: Any SKU with fulfillment rate < 1.0

2. **Average Fulfillment Score (50%)**
   - Measures how well current inventory meets demand
   - Formula: `min(Average Fulfillment Rate, 1.0) × 100 × 50%`
   - Fulfillment Rate = Current Inventory / Expected Demand

3. **Capacity Utilization Score (10%)**
   - Measures warehouse space efficiency
   - Scoring:
     - ≤80% utilization: 100% of weight (10 points)
     - 80-95% utilization: Linearly scaled down
     - >95% utilization: 0 points (overutilized)

#### Special Cases

- **Empty Warehouse**: Health score fixed at 0 (Danger status)
- **Idle Warehouse** (no demand): Health score fixed at 100 (Normal status)

#### Status Levels

- 🟢 **Normal**: Health Score > 80
- 🟡 **Warning**: Health Score 60-80
- 🔴 **Danger**: Health Score < 60

#### Display Features

- Real-time health scores
- Color-coded status badges
- Detailed metric breakdown
- Risk SKU identification
- Capacity utilization tracking
- Fulfillment rate analysis

### 3. Data Management Center

#### Supported Data Tables

1. **SKU Master Data**
   - SKU Code
   - SKU Name
   - Description
   - Timestamps

2. **Warehouse Master Data**
   - Warehouse Code
   - Warehouse Name
   - Type (Central/Regional)
   - Address
   - Location (City - restricted to mainland China)
   - Coordinates (Longitude, Latitude)
   - Status

3. **Current Inventory**
   - SKU Code
   - Warehouse Code
   - Current Quantity
   - Last Counted Timestamp

4. **Demand Forecast**
   - SKU Code
   - Warehouse Code
   - Expected Demand
   - Forecast Accuracy

5. **Transport Cost**
   - Source Warehouse
   - Destination Warehouse
   - Unit Transport Cost

6. **Holding Cost**
   - SKU Code
   - Warehouse Code
   - Unit Holding Cost (default: 0.1)

7. **Shortage Cost**
   - SKU Code
   - Warehouse Code
   - Unit Shortage Cost (default: 1.0)

8. **Warehouse Capacity**
   - Warehouse Code
   - Maximum Capacity

#### Data Operations

**For All Users:**
- View all data tables
- Search and filter data
- Sort by any column
- Export all data to Excel
- Download data templates

**For Admin Users Only:**
- Upload Excel files to update data
- Batch update multiple tables
- Clear and reset data

#### Excel Upload Features

- **File Format**: .xlsx (maximum 10MB)
- **Template Provided**: Standard format for each data table
- **Error Handling**: Comprehensive validation with detailed error messages
- **Validation Types**:
  - File format and size validation
  - Column structure verification
  - Data type validation
  - Cross-reference validation (foreign key checks)
  - Duplicate detection
  - Data completeness checks

#### Error Messages Examples

```
Format Error: "File format error: Only .xlsx format Excel files are supported"
Size Error: "File size exceeds limit: File size is 15MB, exceeds 10MB limit"
Column Error: "Sheet 'SKU Master Data' missing required column: SKU Name"
Type Error: "Data type error: 'Current Inventory' row 5 'Quantity' should be number, actual value 'abc'"
Validation Error: "Warehouse 'W99' in Transport Cost does not exist in Warehouse Master Data"
```

### 4. Parameter Scenario Management

#### Scenario Components

Each scenario includes:

**Cost Coefficients:**
- Transport Cost Coefficient (default: 1.0)
- Holding Cost Coefficient (default: 1.0)
- Shortage Cost Coefficient (default: 1.0)

**Service Level Settings:**
- Target Service Level (default: 95%)

**Transfer Constraints:**
- Minimum Transfer Quantity (default: 10 units)
- Maximum Transfer Quantity (optional, no limit by default)

**Business Rules:**
- Enable/Disable business rule enforcement

**Solver Configuration (for MILP):**
- Solver Type (default: SCIP)
- Time Limit (default: 10 seconds)
- Thread Count (default: 4)
- Precision (default: 0.01)

#### Scenario Operations

- Create new scenarios
- Update existing scenarios
- Delete scenarios (except default)
- Set default scenario
- Apply scenarios to solve operations

### 5. Optimization Algorithms

#### Algorithm 1: Baseline Cost Calculation

**Purpose**: Calculate costs without any inventory transfers

**Process:**
1. For each SKU-warehouse combination:
   - Calculate shortage: `max(0, demand - inventory)`
   - Calculate holding: `max(0, inventory - demand)`
2. Apply cost coefficients
3. Sum all costs

**Output:**
- Total shortage cost
- Total holding cost
- Service level (fulfilled demand / total demand)
- No transfer plans
- Execution time: <0.1 seconds

**Use Case**: Baseline for comparing optimization results

#### Algorithm 2: Heuristic Algorithm

**Purpose**: Fast, greedy optimization for good solutions

**Algorithm Steps:**

1. **Inventory Status Analysis**
   - Identify surplus inventory: `inventory - demand × (1 - service_level)`
   - Identify shortage: `max(0, demand - inventory)`

2. **Supply-Demand Matching**
   - For each SKU, match surplus warehouses to shortage warehouses
   - Calculate priority score for each potential transfer

3. **Priority Calculation**
   ```
   Urgency = (shortage / demand) × unit_shortage_cost × coefficient
   Priority = adjusted_transport_cost - urgency
   ```
   Lower priority = higher importance

4. **Greedy Transfer Generation**
   - Sort transfers by priority
   - Execute transfers respecting:
     - Minimum transfer quantity
     - Maximum transfer quantity
     - Available surplus
     - Warehouse shortage

5. **Cost Calculation**
   - Simulate transfers
   - Calculate final costs
   - Compute service levels

**Output:**
- Transfer plan list
- Total costs (transport + shortage + holding)
- Service level
- Execution time: 1-2 seconds

**Characteristics:**
- Fast execution
- Good quality solutions
- May not be optimal
- Suitable for real-time decision making

#### Algorithm 3: Mathematical Programming (MILP)

**Purpose**: Find optimal solution using operations research

**Model Formulation:**

**Decision Variables:**
- `transfer_quantity[sku, from, to]`: Transfer amount (integer)
- `is_transfer[sku, from, to]`: Binary indicator
- `ending_inventory[sku, warehouse]`: Final inventory (integer)
- `shortage_quantity[sku, warehouse]`: Shortage amount (integer)

**Objective Function:**
```
Minimize: 
  Transport Cost + Shortage Penalty Cost + Holding Cost
```

**Constraints:**

1. **Inventory Balance:**
   ```
   ending_inventory = current_inventory + inflows - outflows - demand + shortage
   ```

2. **Service Level:**
   ```
   shortage ≤ demand × (1 - target_service_level)
   ```

3. **Capacity:**
   ```
   Σ(ending_inventory[sku]) ≤ max_capacity[warehouse]
   ```

4. **Minimum Transfer:**
   ```
   transfer_quantity ≥ min_quantity × is_transfer
   transfer_quantity ≤ BIG_M × is_transfer
   ```

5. **Non-negativity:**
   ```
   All quantities ≥ 0
   ```

**Solver:**
- Engine: Google OR-Tools
- Algorithm: SCIP (default)
- Time Limit: 10 seconds
- Optimality: Proven optimal or best feasible within time limit

**Model Export:**
- LP format (.lp) - human-readable
- MPS format (.mps) - industry standard
- Automatic saving for each solve

**Output:**
- Optimal (or best feasible) transfer plan
- Detailed cost breakdown
- Service levels per SKU-warehouse
- Model files for review
- Execution time: 0.5-10 seconds

**Use Case**: 
- Strategic planning
- Complex scenarios
- When optimality is critical
- Offline batch processing

### 6. Solution History & Results

#### History Features

- View all past optimization runs
- Filter by algorithm type
- Sort by date, cost, or service level
- Quick comparison of results

#### Result Details

For each solve:
- Algorithm used
- Parameter scenario applied
- Execution timestamp
- Total cost breakdown:
  - Transport cost
  - Shortage cost
  - Holding cost
- Overall service level
- Execution time
- Transfer plan details

#### Transfer Plan Display

- SKU identification
- Source warehouse
- Destination warehouse
- Transfer quantity
- Individual transport cost
- Total transfers count

#### Model File Downloads (MILP only)

- Download .lp file (human-readable format)
- Download .mps file (standard format)
- Use for:
  - Model verification
  - Custom analysis
  - Integration with other tools
  - Academic research

### 7. Data Visualization

#### Charts and Graphs

- Warehouse health trend cards
- Cost breakdown pie charts (via result display)
- Service level indicators
- Capacity utilization bars

#### Interactive Tables

- Sortable columns
- Searchable content
- Filterable data
- Responsive design

#### Status Indicators

- Color-coded badges
- Icon indicators (🟢🟡🔴)
- Progress bars
- Alert messages

### 8. System Configuration

#### Preset Data

The system includes realistic preset data:

**Warehouses:**
- Beijing (Central): Latitude 39.9042, Longitude 116.4074
- Shanghai (Regional): Latitude 31.2304, Longitude 121.4737
- Guangzhou (Regional): Latitude 23.1291, Longitude 113.2644

**SKUs:**
- 6 products with diverse demand patterns
- Mixed scenarios: shortage, surplus, balanced

**Costs:**
- Transport costs between all warehouse pairs
- Holding costs for all SKU-warehouse combinations
- Shortage costs for all SKU-warehouse combinations

#### Default Scenario

- Name: "Default Scenario"
- Service Level: 95%
- All coefficients: 1.0
- Min Transfer: 10 units
- No max transfer limit
- Business rules enabled

### 9. API Integration

#### RESTful API

- Complete REST API
- JSON responses
- JWT authentication
- CORS enabled
- OpenAPI/Swagger documentation

#### API Documentation

- Interactive API docs at `/docs`
- Request/response schemas
- Example payloads
- Error codes

### 10. User Experience Features

#### Responsive Design

- Works on desktop, tablet, mobile
- Adaptive layouts
- Touch-friendly controls
- Optimized for various screen sizes

#### Performance

- Fast page loads
- Efficient data fetching
- Optimized algorithms
- Minimal network requests

#### Error Handling

- Graceful error messages
- User-friendly notifications
- Detailed error logs (for admins)
- Recovery suggestions

#### Accessibility

- Semantic HTML
- Keyboard navigation
- Screen reader compatible
- High contrast mode support

## Technical Specifications

### Backend
- Framework: FastAPI
- Language: Python 3.12+
- Optimization: Google OR-Tools 9.14+
- Data Processing: Pandas
- Authentication: JWT (PyJWT)
- Excel: OpenPyXL

### Frontend
- Framework: React 18
- Language: TypeScript 5
- Build Tool: Vite 6
- UI Library: shadcn/ui
- Styling: Tailwind CSS 3
- Icons: Lucide React
- State: React Hooks

### Data Storage
- In-memory (development/demo)
- SQLite/PostgreSQL ready (production)

### Deployment
- Backend: Fly.io (or any container platform)
- Frontend: Static hosting (CDN)
- HTTPS enforced in production

## Future Roadmap

Potential enhancements:
- Real-time collaboration
- Advanced forecasting models
- Multi-period optimization
- Demand sensing integration
- Mobile app
- Batch processing
- Email notifications
- Custom reports
- Integration APIs for ERP systems
- Machine learning for demand prediction
