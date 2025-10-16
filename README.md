# Inventory Allocation Assistant

A comprehensive multi-warehouse inventory management and optimization system.

## System Overview

The Inventory Allocation Assistant is an intelligent decision support system for multi-warehouse inventory management. It provides data analysis and three calculation engines (Baseline, Heuristic, and Mathematical Programming) to help businesses optimize inventory allocation across warehouses.

## Features

### 1. User Management
- Role-based access control (Admin and User roles)
- Admin users can modify data and parameters
- Regular users have read-only access

### 2. Data Management
- **SKU Master Data**: Product information
- **Warehouse Master Data**: Warehouse locations and details
- **Current Inventory**: Real-time stock levels
- **Demand Forecast**: Expected demand per warehouse
- **Transport Cost**: Shipping costs between warehouses
- **Holding Cost**: Storage costs per SKU per warehouse
- **Shortage Cost**: Penalty costs for stockouts
- **Warehouse Capacity**: Maximum storage capacity

All data can be uploaded via Excel files (template provided) or viewed and exported from the UI.

### 3. Warehouse Health Monitoring

Real-time health scoring for each warehouse based on:
- **Risk SKU Ratio Score (40%)**: Percentage of SKUs with insufficient stock
- **Average Fulfillment Score (50%)**: Average fulfillment rate across all SKUs
- **Capacity Utilization Score (10%)**: Warehouse capacity usage

Health statuses:
- 🟢 Normal: Score > 80
- 🟡 Warning: Score 60-80
- 🔴 Danger: Score < 60

### 4. Calculation Engines

#### Baseline Cost Calculation
- Calculates costs without any transfers
- Fast evaluation of current state
- Provides baseline for comparison

#### Heuristic Algorithm
- Fast greedy approach
- Matches surplus to deficit using priority scoring
- Typically solves in < 2 seconds
- Good quality solutions

#### Mathematical Programming (MILP)
- Optimal solution using Google OR-Tools
- SCIP solver backend
- Saves model files (.lp and .mps formats)
- Time limit: 10 seconds

### 5. Parameter Scenarios
- Configure optimization parameters
- Multiple scenarios can be saved
- Parameters include:
  - Cost coefficients
  - Service level targets
  - Transfer quantity limits
  - Solver settings

### 6. Solution History
- View past optimization results
- Compare different algorithms and scenarios
- Export results for analysis

## Technology Stack

### Backend
- **Framework**: FastAPI
- **Optimization**: Google OR-Tools (SCIP solver)
- **Authentication**: JWT tokens with SHA256 hashing
- **Data Processing**: Pandas
- **Excel Support**: OpenPyXL

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **UI Components**: shadcn/ui
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **Charts**: Recharts

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Poetry (Python package manager)
- npm (Node package manager)

### Backend Setup

```bash
cd inventory-backend
poetry install
poetry run fastapi dev src/app/main.py
```

Backend will be available at http://localhost:8000

### Frontend Setup

```bash
cd inventory-frontend
npm install
npm run dev
```

Frontend will be available at http://localhost:5173

### Default Credentials

**Admin User:**
- Email: admin@example.com
- Password: admin123

**Regular User:**
- Email: user@example.com
- Password: user123

## Preset Data

The system comes with preset data:

**Warehouses:**
1. W01 - Beijing Warehouse (Central)
2. W02 - Shanghai Warehouse (Regional)
3. W03 - Guangzhou Warehouse (Regional)

**SKUs:**
- SKU001 to SKU006 (various demand patterns)

**Transport Costs:**
- Symmetric costs between all warehouse pairs
- Range: 2.0 - 3.5 per unit

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Get current user info

### Data Management
- `GET /api/data/sku-master` - Get SKU data
- `GET /api/data/warehouse-master` - Get warehouse data
- `GET /api/data/current-inventory` - Get inventory levels
- `GET /api/data/demand-forecast` - Get demand forecasts
- `GET /api/data/transport-cost` - Get transport costs
- `GET /api/data/holding-cost` - Get holding costs
- `GET /api/data/shortage-cost` - Get shortage costs
- `GET /api/data/warehouse-capacity` - Get capacity data
- `POST /api/data/upload` - Upload Excel data (Admin only)
- `GET /api/data/download-template` - Download Excel template
- `GET /api/data/export-all` - Export all data to Excel

### Health Monitoring
- `GET /api/health/warehouse` - Get warehouse health scores

### Scenarios
- `GET /api/scenarios/` - List all scenarios
- `GET /api/scenarios/{id}` - Get scenario details
- `POST /api/scenarios/` - Create scenario (Admin only)
- `PUT /api/scenarios/{id}` - Update scenario (Admin only)
- `DELETE /api/scenarios/{id}` - Delete scenario (Admin only)

### Solve
- `POST /api/solve/execute` - Execute optimization
- `GET /api/solve/history` - Get solve history
- `GET /api/solve/history/{id}` - Get solve result details
- `GET /api/solve/history/{id}/model/{format}` - Download model file (lp/mps)

## Important Notes

1. **In-Memory Database**: All data is stored in memory and will be reset when the backend restarts. This is by design for a proof-of-concept system.

2. **Data Persistence**: For production use, integrate a real database (PostgreSQL recommended).

3. **Security**: The current authentication uses SHA256 hashing for simplicity. For production, use proper bcrypt or similar.

4. **Optimization Time Limits**: MILP solver has a 10-second timeout. Complex problems may return sub-optimal solutions.

## Future Enhancements

Potential improvements for production deployment:
- Persistent database integration
- Enhanced security with proper password hashing
- Real-time notifications
- Advanced visualization and reporting
- Batch optimization scheduling
- Multi-period planning
- Integration with ERP systems

## License

This is a demonstration project.

## Support

For questions or issues, please contact the development team.
