from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.database import engine
from app import models
from app.routers import auth, menu, tables, reservations, admin

load_dotenv()

# Create all database tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title       = "Restaurant Table Reservation System — API",
    description = "Team 2 | Hackathon Full-Stack Project",
    version     = "1.0.0",
)

# ─── CORS ───────────────────────────────────────────────────────────────────
# Allow requests from the React frontend (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ─── Routers ────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(tables.router)
app.include_router(reservations.router)
app.include_router(admin.router)


# ─── Health check ───────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "status"  : "ok",
        "message" : "Restaurant Table Reservation API is running",
        "docs"    : "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
