
from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, Request, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import certifi
import os
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path


# ---------- Config ----------
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env', override=True)

mongo_url = os.environ.get('MONGO_URL', '').strip()
db_name = os.environ.get('DB_NAME', 'test_database').strip()

# ---------- Logging ----------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ---------- Lifespan (DB connect/disconnect) ----------
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.mongo_client = AsyncIOMotorClient(
    mongo_url,
    tlsCAFile=certifi.where()
)
    app.state.db = app.state.mongo_client[db_name]
    logger.info("MongoDB connected.")
    yield
    app.state.mongo_client.close()
    logger.info("MongoDB disconnected.")

# ---------- App ----------
app = FastAPI(lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ---------- CORS ----------
cors_origins_str = os.environ.get("CORS_ORIGINS", "*")
origins = [o.strip() for o in cors_origins_str.split(",") if o.strip()]

app.add_middleware (
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Static menu data ----------
MENU_DATA = [
    {
        "category": "Special Series",
        "note": "All drinks 55 php",
        "subgroups": [
            {
                "name": "Shiro Series",
                "items": [
                    {"name": "White Mocha", "price_solo": 55, "price_jumbo": None},
                    {"name": "Spanish Latte", "price_solo": 55, "price_jumbo": None},
                    {"name": "Kape Tisoy", "price_solo": 55, "price_jumbo": None},
                ],
            },
            {
                "name": "Choco Series",
                "items": [
                    {"name": "Cookie Monster", "price_solo": 55, "price_jumbo": None},
                    {"name": "Choco Duo", "price_solo": 55, "price_jumbo": None},
                    {"name": "Dark Mocha", "price_solo": 55, "price_jumbo": None},
                ],
            },
        ],
    },
    {
        "category": "Iced Lattes",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Signature Cheesu", "price_solo": 39, "price_jumbo": 49},
            {"name": "Mocha Blanca", "price_solo": 39, "price_jumbo": 49},
            {"name": "Caramel Macchiato", "price_solo": 39, "price_jumbo": 49},
            {"name": "Salted Caramel", "price_solo": 39, "price_jumbo": 49},
            {"name": "Chocolate", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha Latte", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha Blanca", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Amerikano",
        "note": "Solo: 29 php | Jumbo: 39 php",
        "items": [
            {"name": "Original", "price_solo": 29, "price_jumbo": 39},
            {"name": "Amerikano Caramel", "price_solo": 29, "price_jumbo": 39},
            {"name": "Amerikano Chocolate", "price_solo": 29, "price_jumbo": 39},
            {"name": "Amerikano Blanca", "price_solo": 29, "price_jumbo": 39},
        ],
    },
    {
        "category": "Bubble Teas",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Cheesu Pearl", "price_solo": 39, "price_jumbo": 49},
            {"name": "Cookies and Cream", "price_solo": 39, "price_jumbo": 49},
            {"name": "Wintermelon", "price_solo": 39, "price_jumbo": 49},
            {"name": "Okinawa", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha", "price_solo": 39, "price_jumbo": 49},
            {"name": "Hokkaido", "price_solo": 39, "price_jumbo": 49},
            {"name": "Chocolate", "price_solo": 39, "price_jumbo": 49},
            {"name": "Salted Caramel", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Non-Caffeine",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Iced Choco", "price_solo": 39, "price_jumbo": 49},
            {"name": "Strawberry Cheesu", "price_solo": 39, "price_jumbo": 49},
            {"name": "Cookies and Cream", "price_solo": 39, "price_jumbo": 49},
            {"name": "Blanca Cheesu", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Fruit Teas",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Grapes", "price_solo": 39, "price_jumbo": 49},
            {"name": "Tropical Berries", "price_solo": 39, "price_jumbo": 49},
            {"name": "Lychee", "price_solo": 39, "price_jumbo": 49},
            {"name": "Green Apple", "price_solo": 39, "price_jumbo": 49},
            {"name": "Fuji Apple", "price_solo": 39, "price_jumbo": 49},
            {"name": "Strawberry", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Hot Drinks (12oz)",
        "note": "39 php each",
        "items": [
            {"name": "Barako", "price_solo": 39, "price_jumbo": None},
            {"name": "Hot Choco", "price_solo": 39, "price_jumbo": None},
            {"name": "Caramel", "price_solo": 39, "price_jumbo": None},
            {"name": "Cheesu", "price_solo": 39, "price_jumbo": None},
            {"name": "Hot Matcha", "price_solo": 39, "price_jumbo": None},
            {"name": "Blanca", "price_solo": 39, "price_jumbo": None},
        ],
    },
    {
        "category": "Add-Ons",
        "note": "Optional extras",
        "items": [
            {"name": "Espresso Shot", "price_solo": 5, "price_jumbo": None},
            {"name": "Pearls", "price_solo": 10, "price_jumbo": None},
            {"name": "Crystals", "price_solo": 10, "price_jumbo": None},
            {"name": "Cream Puff", "price_solo": 10, "price_jumbo": None},
        ],
    },
]

# ---------- Models ----------
class ContactMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    contact: str
    subject: str = "General Inquiry"
    message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ContactCreate(BaseModel):
    name: str
    contact: str
    subject: str = "General Inquiry"
    message: str

class StatusUpdate(BaseModel):
    status: str

class OrderItem(BaseModel):
    name: str
    category: str
    size: str  # "Solo" | "Jumbo" | "Regular"
    price: int
    quantity: int

class OrderCreate(BaseModel):
    customer_name: str
    contact: str
    notes: Optional[str] = ""
    items: List[OrderItem]

class Order(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_name: str
    contact: str
    notes: Optional[str] = ""
    items: List[OrderItem]
    total: int
    status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ---------- Routes ----------
@api_router.get("/")
async def root():
    return {"message": "KKOPi.Tea API is running"}

@api_router.get("/menu")
async def get_menu():
    return {"menu": MENU_DATA}

@api_router.post("/orders", response_model=Order)
async def create_order(payload: OrderCreate, request: Request):
    if not payload.items:
        raise HTTPException(status_code=400, detail="Order must contain at least one item")

    total = sum(item.price * item.quantity for item in payload.items)
    order = Order(
        customer_name=payload.customer_name.strip(),
        contact=payload.contact.strip(),
        notes=(payload.notes or "").strip(),
        items=payload.items,
        total=total,
    )

    doc = order.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await request.app.state.db.orders.insert_one(doc)
    return order

@api_router.get("/orders", response_model=List[Order])
async def list_orders(request: Request):
    docs = await request.app.state.db.orders.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return docs

@api_router.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: str, request: Request):
    doc = await request.app.state.db.orders.find_one({"id": order_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Order not found")
    return doc

@api_router.post("/contact", response_model=ContactMessage)
async def create_contact(payload: ContactCreate, request: Request):
    if not payload.name.strip() or not payload.contact.strip() or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Name, contact, and message are required")
    msg = ContactMessage(
        name=payload.name.strip(),
        contact=payload.contact.strip(),
        subject=payload.subject.strip(),
        message=payload.message.strip(),
    )
    doc = msg.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await request.app.state.db.contact_messages.insert_one(doc)
    return msg

@api_router.get("/contact", response_model=List[ContactMessage])
async def list_contact_messages(request: Request):
    docs = await request.app.state.db.contact_messages.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return docs

@api_router.patch("/orders/{order_id}/status")
async def update_order_status(order_id: str, payload: StatusUpdate, request: Request):
    allowed = {"pending", "done", "cancelled"}
    if payload.status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {', '.join(allowed)}")
    result = await request.app.state.db.orders.update_one(
        {"id": order_id}, {"$set": {"status": payload.status}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"id": order_id, "status": payload.status}

# ---------- Register router ----------
app.include_router(api_router)
