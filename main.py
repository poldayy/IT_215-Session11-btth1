from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, Field
from datetime import datetime

DATABASE_URL = "mysql+pymysql://root:123456@localhost/parking_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

app = FastAPI()

# Model
class ParkingSlot(Base):
    __tablename__ = "parking_slots"

    id = Column(Integer, primary_key=True, index=True)
    slot_code = Column(String(50), unique=True, nullable=False)
    zone_name = Column(String(255), nullable=False)
    max_weight = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)

Base.metadata.create_all(bind=engine)

# Schema
class ParkingCreate(BaseModel):
    slot_code: str = Field(min_length=2)
    zone_name: str = Field(min_length=2)
    max_weight: int = Field(gt=0)

# Database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Response
def response(status, message, error, data, path):
    return {
        "statusCode": status,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now().isoformat()
    }

# POST
@app.post("/parking-slots", status_code=201)
def create_slot(slot: ParkingCreate, db: Session = Depends(get_db)):

    if db.query(ParkingSlot).filter(
        ParkingSlot.slot_code == slot.slot_code
    ).first():
        raise HTTPException(400, "Slot code already exists")

    try:
        new_slot = ParkingSlot(**slot.model_dump())
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return response(
            201,
            "Thêm vị trí đỗ xe thành công",
            None,
            new_slot.__dict__,
            "/parking-slots"
        )

    except:
        db.rollback()
        raise

# GET ALL
@app.get("/parking-slots")
def get_slots(db: Session = Depends(get_db)):
    return response(
        200,
        "Lấy danh sách thành công",
        None,
        db.query(ParkingSlot).all(),
        "/parking-slots"
    )

# GET DETAIL
@app.get("/parking-slots/{slot_id}")
def get_slot(slot_id: int, db: Session = Depends(get_db)):
    slot = db.query(ParkingSlot).filter(
        ParkingSlot.id == slot_id
    ).first()

    if not slot:
        raise HTTPException(404, "Parking slot not found")

    return response(
        200,
        "Lấy chi tiết thành công",
        None,
        slot,
        f"/parking-slots/{slot_id}"
    )