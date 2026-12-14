from datetime import date, timedelta
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.database import get_connection, init_db


app = FastAPI(
    title="Plant Care Calendar API",
    version="1.0.0",
    description="API для ведения календаря полива растений"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


class PlantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    watering_interval_days: int = Field(ge=1, le=365)


def row_to_dict(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "watering_interval_days": row["watering_interval_days"],
        "last_watered": row["last_watered"],
        "next_watering": row["next_watering"],
    }


@app.get("/api/plants")
def get_plants():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM plants ORDER BY next_watering, name"
        ).fetchall()

    return [row_to_dict(row) for row in rows]


@app.post("/api/plants", status_code=201)
def create_plant(plant: PlantCreate):
    today = date.today()
    next_watering = today + timedelta(days=plant.watering_interval_days)

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO plants (
                name,
                watering_interval_days,
                last_watered,
                next_watering
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                plant.name,
                plant.watering_interval_days,
                today.isoformat(),
                next_watering.isoformat(),
            ),
        )

        connection.commit()

        row = connection.execute(
            "SELECT * FROM plants WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return row_to_dict(row)


@app.post("/api/plants/{plant_id}/water")
def water_plant(plant_id: int):
    today = date.today()

    with get_connection() as connection:
        plant = connection.execute(
            "SELECT * FROM plants WHERE id = ?",
            (plant_id,),
        ).fetchone()

        if plant is None:
            raise HTTPException(status_code=404, detail="Plant not found")

        next_watering = today + timedelta(
            days=plant["watering_interval_days"]
        )

        connection.execute(
            """
            UPDATE plants
            SET last_watered = ?, next_watering = ?
            WHERE id = ?
            """,
            (
                today.isoformat(),
                next_watering.isoformat(),
                plant_id,
            ),
        )

        connection.commit()

        row = connection.execute(
            "SELECT * FROM plants WHERE id = ?",
            (plant_id,),
        ).fetchone()

    return row_to_dict(row)


@app.delete("/api/plants/{plant_id}", status_code=204)
def delete_plant(plant_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM plants WHERE id = ?",
            (plant_id,),
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Plant not found")


STATIC_DIR = Path(__file__).parent / "static"

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")
