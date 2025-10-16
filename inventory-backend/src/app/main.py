from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, data, scenarios, solve, health

app = FastAPI(title="Inventory Allocation Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(data.router)
app.include_router(scenarios.router)
app.include_router(solve.router)
app.include_router(health.router)

@app.get("/")
async def root():
    return {"message": "Inventory Allocation Assistant API"}

@app.get("/health-check")
async def health_check():
    return {"status": "healthy"}
