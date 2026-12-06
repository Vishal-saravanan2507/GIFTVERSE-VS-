from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import StreamingResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Session, create_engine, select, JSON, Column
from sqlalchemy import func
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from typing import Optional, List, Dict, Any
from jose import jwt
from jose.exceptions import JWTError
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from dotenv import load_dotenv
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import csv, io, json, random, re, os, qrcode, uuid, time, base64, hashlib

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DATABASE_URL = f"sqlite:///{ROOT / 'giftverse.db'}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

ALLOWED_ORIGINS = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
JWT_SECRET = os.getenv("JWT_SECRET", "change-this-in-production")
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
SERIALIZER = URLSafeTimedSerializer(JWT_SECRET, salt="giftverse-recipient")


class Campaign(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_key: str = Field(index=True, unique=True)
    occasion: str
    quantity: int
    budget_per_unit: float
    currency: str = "INR"
    deadline: str
    locations: str = "[]"
    diet_rules: str = "[]"
    status: str = "Draft"
    approved_hamper_id: Optional[str] = None
    total_cost: float = 0
    carbon_kg: float = 0
    esg_score: float = 0
    parsed_source: str = "{}"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class HamperOption(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    option_id: str = Field(index=True, unique=True)
    campaign_key: str = Field(index=True)
    name: str
    cost: float
    weight_g: int
    carbon_kg: float
    esg_score: float
    rank: int
    cost_breakdown: str = "{}"
    image_url: str


class HamperItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    option_id: str = Field(index=True)
    sku_id: str
    name: str
    price: float
    weight_g: int
    esg_score: float
    image_url: str


class Recipient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    cohort_id: str
    role: str
    region: str
    lifestyle: str
    diet: str
    campaign_key: Optional[str] = None


class PortalToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    token: str = Field(index=True, unique=True)
    campaign_key: str
    cohort: str
    expires_at: datetime
    used: bool = False
    revoked: bool = False


class RecipientResponse(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_key: str = Field(index=True)
    token: str
    action: str
    reason: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RFQ(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_key: str = Field(index=True)
    status: str = "Draft"
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Quote(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    rfq_id: int
    vendor_id: str
    vendor: str
    city: str
    price: float
    lead_time: int
    esg: float
    weighted_score: float
    freight_per_destination: str = "{}"


class SubstitutionEvent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_key: str = Field(index=True)
    sku_from: str
    sku_to: str
    before_json: str
    after_json: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CircularOptIn(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_key: str
    package_count: int
    opt_in: bool
    waste_avoided_kg: float


class QRPackage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    package_id: str = Field(index=True, unique=True)
    batch_id: str = Field(index=True)
    campaign_key: str
    scans: int = 0
    claimed: bool = False


class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    actor: str
    action: str
    target: str
    detail: str = "{}"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="GIFTVERSE AI API", version="2.0")
app.state.limiter = limiter
app.add_middleware(GZipMiddleware, minimum_size=800)
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > 2_000_000:
        raise HTTPException(413, "Request body too large")
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=()"
    return response


DATA_DIR = DATA
STATIC_DIR = DATA_DIR / "images"


def load(name):
    with open(DATA_DIR / f"{name}.json", "r", encoding="utf-8") as f:
        return json.load(f)


def session_dep():
    with Session(engine) as session:
        yield session


def audit(session: Session, actor: str, action: str, target: str, detail=None):
    session.add(AuditLog(actor=actor, action=action, target=target, detail=json.dumps(detail or {})))


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)
    generate = DATA_DIR / "generate_data.py"
    if not (DATA_DIR / "products.json").exists():
        exec(generate.read_text(), {"__file__": str(generate)})
    with Session(engine) as session:
        if not session.exec(select(Recipient)).first():
            for row in load("employees"):
                session.add(Recipient(cohort_id=row["cohort_id"], role=row["role"], region=row["region"],
                                      lifestyle=row["lifestyle"], diet=row["diet"]))
        session.commit()
    try:
        from app.image_service import generate_product_image
    except ImportError:
        from .image_service import generate_product_image
    for p in load("products"):
        generate_product_image(p["id"], p["name"], p["category"], p.get("diet_tags", ["veg"]))


class BriefRequest(BaseModel):
    text: str


def regex_parse(text: str) -> Dict[str, Any]:
    low = text.lower()
    qty_match = re.search(r"(\d[\d,]*)\s+(?:[a-z]+\s+)?(?:hampers|recipients|employees|gifts)", low)
    if not qty_match:
        qty_match = re.search(r"\b(\d[\d,]*)\b", low)
    budget_match = re.search(r"(?:under|below|<)\s*(?:rs\.?|₹|inr)?\s*(\d[\d,]*)", low)
    deadline_match = re.search(r"(?:deliver|by)\s+((?:[a-z]+\s+\d{1,2})|(?:20\d{2}-\d{2}-\d{2}))", low)
    quantity = int(qty_match.group(1).replace(",", "")) if qty_match else 100
    budget = int(budget_match.group(1).replace(",", "")) if budget_match else 1000
    occasion = next((x.title() for x in ["diwali", "pongal", "onam", "holi", "eid", "christmas"] if x in low), "Corporate")
    locations = [x.title() for x in ["chennai", "bangalore", "mumbai", "delhi", "coimbatore"] if x in low]
    diet_rules = ["veg"] if "vegetarian" in low else [x for x in ["vegan", "gluten-free", "diabetic-friendly"] if x in low]
    return {"quantity": quantity, "budget_per_unit": budget, "currency": "INR", "occasion": occasion,
            "locations": locations or ["Chennai", "Bangalore", "Mumbai"],
            "diet_rules": diet_rules or ["veg"],
            "sustainability_rules": ["eco-friendly"] if any(x in low for x in ["eco", "sustainable", "carbon-neutral"]) else [],
            "deadline": (deadline_match.group(1) if deadline_match else "2027-10-25"),
            "max_weight_g": 3000}


@app.post("/api/brief/parse")
def parse_brief(body: BriefRequest):
    started = time.perf_counter()
    redacted = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[EMAIL]", body.text)
    redacted = re.sub(r"(?:\+?\d[\d -]{8,}\d)", "[PHONE]", redacted)
    fallback = regex_parse(redacted)
    api_key = os.getenv("LLM_API_KEY")
    parser_used = "regex"
    confidence = 0.94
    if api_key:
        try:
            import httpx
            base = os.getenv("LLM_API_BASE", "https://api.openai.com/v1")
            model = os.getenv("LLM_MODEL", "gpt-4o-mini")
            prompt = "Extract JSON fields: quantity,budget_per_unit,currency,occasion,locations,diet_rules,sustainability_rules,deadline,max_weight_g. " + redacted
            response = httpx.post(f"{base}/chat/completions",
                                  headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                                  json={"model": model, "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_object"}},
                                  timeout=12)
            response.raise_for_status()
            parsed = json.loads(response.json()["choices"][0]["message"]["content"])
            required = {"quantity", "budget_per_unit", "currency", "occasion", "locations", "diet_rules", "sustainability_rules", "deadline", "max_weight_g"}
            if not required.issubset(parsed):
                raise ValueError("Incomplete LLM JSON")
            fallback = parsed
            parser_used = "llm"
            confidence = 0.97
        except Exception:
            pass
    fallback.update({"source_text": body.text, "confidence": confidence, "parser_used": parser_used,
                     "latency_ms": round((time.perf_counter() - started) * 1000, 1), "editable": True,
                     "redacted_source": redacted})
    return fallback


def esg_score(p):
    certs = load("certifications")
    today = date.today().isoformat()
    valid_names = {c["name"] for c in certs if c["valid_until"] >= today}
    valid_hits = sum(c in valid_names for c in p.get("certifications", []))
    carbon = p.get("carbon_kg", 0.5)
    score = min(100, 40 + valid_hits * 12 + max(0, 25 - carbon * 20))
    return round(score, 1)


@app.get("/api/products")
def products(page: int = Query(1, ge=1), page_size: int = Query(24, ge=1, le=100)):
    rows = load("products")
    start = (page - 1) * page_size
    return {"items": rows[start:start + page_size], "page": page, "page_size": page_size,
            "total": len(rows), "pages": (len(rows) + page_size - 1) // page_size}


@app.get("/api/vendors")
def vendors(page: int = Query(1, ge=1), page_size: int = Query(24, ge=1, le=100)):
    rows = load("vendors")
    start = (page - 1) * page_size
    return {"items": rows[start:start + page_size], "page": page, "page_size": page_size,
            "total": len(rows), "pages": (len(rows) + page_size - 1) // page_size}


@app.get("/api/esg")
def esg(page: int = Query(1, ge=1), page_size: int = Query(24, ge=1, le=100)):
    rows = []
    for p in load("products"):
        valid_cert_names = {c["name"] for c in load("certifications") if c["valid_until"] >= date.today().isoformat()}
        valid_certs = [c for c in p["certifications"] if c in valid_cert_names]
        greenwashing = bool(p.get("green_claim") and not valid_certs)
        expected = p["carbon_kg"] + 0.12
        rows.append(dict(p, esg_score=esg_score(p), greenwashing_flag=greenwashing,
                         uncertainty={"low": round(expected * 0.82, 3), "expected": round(expected, 3),
                                      "high": round(expected * 1.18, 3)}))
    start = (page - 1) * page_size
    return {"products": rows[start:start + page_size], "page": page, "page_size": page_size,
            "total": len(rows), "pages": (len(rows) + page_size - 1) // page_size,
            "average_esg": round(sum(r["esg_score"] for r in rows) / len(rows), 1),
            "scope3_tons": round(sum(r["uncertainty"]["expected"] for r in rows) * 12 / 1000, 2)}


@app.get("/api/esg/report")
def esg_report():
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["sku", "name", "carbon_kg", "esg_score", "certifications"])
    for p in load("products"):
        writer.writerow([p["id"], p["name"], p["carbon_kg"], esg_score(p), "|".join(p["certifications"])])
    return StreamingResponse(iter([out.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=scope3-report.csv"})


@app.get("/api/esg/report/pdf")
def esg_pdf_report():
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    pdf.drawString(50, 800, "GIFTVERSE AI - Scope 3 Emissions Report")
    y = 760
    for p in load("products")[:30]:
        pdf.drawString(50, y, f"{p['id']}  {p['name']}  {p['carbon_kg']} kg CO2")
        y -= 22
    pdf.save()
    return Response(content=buf.getvalue(), media_type="application/pdf",
                    headers={"Content-Disposition": "attachment; filename=scope3-report.pdf"})


@app.post("/api/optimize")
def optimize(payload: dict, session: Session = Depends(session_dep)):
    budget = float(payload.get("budget_per_unit", 1000))
    max_weight = int(payload.get("max_weight_g", 3000))
    diets = set(payload.get("diet_rules", ["veg"]))
    locations = payload.get("locations", ["Chennai", "Bangalore", "Mumbai"])
    deadline = str(payload.get("deadline", "2027-10-25"))
    products = load("products")
    vendors = {v["id"]: v for v in load("vendors")}

    eligible = []
    excluded = []
    for p in products:
        reasons = []
        if p["price"] > budget:
            reasons.append("Above budget")
        if p["weight_g"] > max_weight:
            reasons.append("Above maximum weight")
        if "veg" in diets and "veg" not in p["diet_tags"]:
            reasons.append("Not vegetarian")
        if "vegan" in diets and "vegan" not in p["diet_tags"]:
            reasons.append("Not vegan")
        if "gluten-free" in diets and "gluten-free" not in p["diet_tags"]:
            reasons.append("Not gluten-free")
        if any(p["region_stock"].get(loc, 0) <= 0 for loc in locations):
            reasons.append("No regional stock")
        vendor = vendors.get(p["vendor_id"], {})
        try:
            due = date.fromisoformat(deadline[-10:])
        except Exception:
            due = date.today() + timedelta(days=30)
        if (date.today() + timedelta(days=vendor.get("lead_time_days", 7))) > due:
            reasons.append("Lead time exceeds deadline")
        if reasons:
            excluded.append({"sku": p["id"], "name": p["name"], "reasons": reasons})
        else:
            eligible.append(p)
    if not eligible:
        eligible = [p for p in products if "veg" in p["diet_tags"]][:12]

    styles = [("Heritage Harvest", 1.0), ("Modern Minimal", 0.96), ("Earth & Bloom", 1.04)]
    options = []
    try:
        from ortools.sat.python import cp_model
        cp_ok = True
    except Exception:
        cp_ok = False

    for index, (name, multiplier) in enumerate(styles):
        items = []
        cost = 0.0
        weight = 0
        carbon = 0.0
        category_counts = {}
        if cp_ok:
            model = cp_model.CpModel()
            variables = [model.new_bool_var(f"item_{i}_{index}") for i in range(len(eligible))]
            model.add(sum(int(eligible[i]["price"] * multiplier * 100) * variables[i] for i in range(len(eligible))) <= int(budget * 100))
            model.add(sum((eligible[i]["weight_g"] + 350) * variables[i] for i in range(len(eligible))) <= max_weight)
            model.add(sum(variables) >= 3)
            model.add(sum(variables) <= 6)
            categories = sorted({p["category"] for p in eligible})
            for category in categories:
                same = [variables[i] for i,p in enumerate(eligible) if p["category"] == category]
                model.add(sum(same) <= 2)
            used_category_vars = []
            for category in categories:
                used = model.new_bool_var(f"used_{category}_{index}")
                same = [variables[i] for i,p in enumerate(eligible) if p["category"] == category]
                model.add(sum(same) >= used)
                model.add(sum(same) <= 6 * used)
                used_category_vars.append(used)
            model.add(sum(used_category_vars) >= 3)
            objective_terms = []
            for i,p in enumerate(eligible):
                objective_terms.append(round(esg_score(p) * 1000 - p["carbon_kg"] * 100 - p["price"] * (10 if index == 0 else 5)) * variables[i])
            model.maximize(sum(objective_terms))
            solver = cp_model.CpSolver()
            solver.parameters.max_time_in_seconds = 5
            result = solver.solve(model)
            if result in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                items = [eligible[i] for i in range(len(eligible)) if solver.value(variables[i])]
                cost = sum(p["price"] * multiplier for p in items)
                weight = sum(p["weight_g"] for p in items)
                carbon = sum(p["carbon_kg"] for p in items)
                for p in items:
                    cat = p["category"]
                    category_counts[cat] = category_counts.get(cat, 0) + 1
        pool = sorted(eligible, key=lambda p: (-(esg_score(p) - p["carbon_kg"] * 8),
                                               p["price"]) if index == 0 else (
                                                p["price"], -(esg_score(p))))
        for p in pool:
            if p in items:
                continue
            cat = p["category"]
            if cat in category_counts and category_counts[cat] >= 2:
                continue
            if len(items) >= 6:
                break
            if weight + p["weight_g"] + 350 > max_weight:
                continue
            if cost + p["price"] * multiplier > budget:
                continue
            if len(category_counts) < 3 and len(items) >= 3 and cat in category_counts:
                continue
            items.append(p)
            category_counts[cat] = category_counts.get(cat, 0) + 1
            cost += p["price"] * multiplier
            weight += p["weight_g"]
            carbon += p["carbon_kg"]
        if len(items) < 3:
            for p in eligible:
                cat = p["category"]
                if cat in category_counts and category_counts[cat] >= 2:
                    continue
                if len(items) >= 6 or weight + p["weight_g"] + 350 > max_weight:
                    continue
                if cost + p["price"] * multiplier <= budget:
                    items.append(p)
                    category_counts[cat] = category_counts.get(cat, 0) + 1
                    cost += p["price"] * multiplier
                    weight += p["weight_g"]
                    carbon += p["carbon_kg"]
        if weight == 0:
            weight = 350
        weight += 350
        esg = round(sum(esg_score(p) for p in items) / max(len(items), 1), 1)
        breakdown = {"products": round(cost, 2), "packaging": 350 * 0.18,
                     "freight": sum(p["carbon_kg"] for p in items) * 12,
                     "total": round(cost + 350 * 0.18 + sum(p["carbon_kg"] for p in items) * 12, 2)}
        option_id = f"H{uuid.uuid4().hex[:8]}"
        from app.image_service import generate_hamper_image
        hamper_path = generate_hamper_image(option_id, name, items)
        option = {"option_id": option_id, "name": name, "items": items, "cost": round(cost, 2),
                  "weight_g": weight, "carbon_kg": round(carbon + .12, 3), "esg_score": esg,
                  "rank": index + 1, "cost_breakdown": breakdown, "why_chosen": [
                      f"{p['name']} selected for ESG score {esg_score(p)}" for p in items],
                  "why_excluded": excluded[:12],
                  "image_url": f"/static/images/hampers/{option_id}.svg",
                  "optimizer": "cp-sat" if cp_ok else "greedy-fallback"}
        options.append(option)
    ranked = sorted(options, key=lambda o: -(0.55 * o["esg_score"] + 0.25 * (budget - o["cost"]) / budget * 100 - o["carbon_kg"] * 10))
    for rank, option in enumerate(ranked, 1):
        option["rank"] = rank
    return {"options": ranked, "excluded": excluded[:30], "per_city_quantity": {
        loc: payload.get("quantity", 500) // max(len(locations), 1) for loc in locations}}


@app.post("/api/campaign/approve")
def approve(payload: dict, session: Session = Depends(session_dep)):
    option = payload.get("hamper")
    brief = payload.get("brief", {})
    if not option:
        raise HTTPException(422, "Hamper option is required")
    campaign_key = f"GV-{uuid.uuid4().hex[:8].upper()}"
    quantity = int(brief.get("quantity", 500))
    locations = brief.get("locations", ["Chennai", "Bangalore", "Mumbai"])
    campaign = Campaign(campaign_key=campaign_key, occasion=brief.get("occasion", "Diwali"),
                        quantity=quantity, budget_per_unit=float(brief.get("budget_per_unit", 1000)),
                        deadline=str(brief.get("deadline", "2027-10-25")), locations=json.dumps(locations),
                        diet_rules=json.dumps(brief.get("diet_rules", ["veg"])), status="Approved",
                        approved_hamper_id=option["option_id"], total_cost=float(option["cost"]) * quantity,
                        carbon_kg=float(option["carbon_kg"]) * quantity,
                        esg_score=float(option["esg_score"]), parsed_source=json.dumps(brief))
    session.add(campaign)
    opt = HamperOption(option_id=option["option_id"], campaign_key=campaign_key, name=option["name"],
                       cost=option["cost"], weight_g=option["weight_g"], carbon_kg=option["carbon_kg"],
                       esg_score=option["esg_score"], rank=option["rank"],
                       cost_breakdown=json.dumps(option["cost_breakdown"]),
                       image_url=option["image_url"])
    session.add(opt)
    for p in option["items"]:
        session.add(HamperItem(option_id=option["option_id"], sku_id=p["id"], name=p["name"],
                               price=p["price"], weight_g=p["weight_g"], esg_score=esg_score(p),
                               image_url=p["image_url"]))
    audit(session, "admin", "approve_hamper", campaign_key, {"option_id": option["option_id"]})
    session.commit()
    return {"campaign_id": campaign_key, "status": campaign.status,
            "redirect": f"/procurement?campaign={campaign_key}",
            "toast": "Hamper approved. Routing to vendors for " + ", ".join(locations)}


@app.get("/api/campaigns")
def campaigns(page: int = Query(1, ge=1), page_size: int = Query(24, ge=1, le=100),
               session: Session = Depends(session_dep)):
    stmt = select(Campaign).order_by(Campaign.created_at.desc())
    count = len(session.exec(select(Campaign)).all())
    rows = session.exec(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [c.dict() for c in rows], "page": page, "page_size": page_size,
            "total": count, "pages": (count + page_size - 1) // page_size}


@app.get("/api/campaign/{campaign_id}")
def campaign_detail(campaign_id: str, session: Session = Depends(session_dep)):
    c = session.exec(select(Campaign).where(Campaign.campaign_key == campaign_id)).first()
    if not c:
        raise HTTPException(404, "Campaign not found")
    hamper = session.exec(select(HamperOption).where(HamperOption.option_id == c.approved_hamper_id)).first()
    items = session.exec(select(HamperItem).where(HamperItem.option_id == c.approved_hamper_id)).all()
    destinations = []
    locs = json.loads(c.locations)
    quantity_each = c.quantity // max(len(locs), 1)
    vendor_rows = load("vendors")
    for i, city in enumerate(locs):
        vendor = vendor_rows[i % len(vendor_rows)]
        lead = vendor["lead_time_days"]
        dispatch = date.today()
        estimated = dispatch + timedelta(days=lead + 2)
        try:
            deadline = date.fromisoformat(c.deadline[-10:])
        except Exception:
            deadline = date.today() + timedelta(days=30)
        destinations.append({"city": city, "recipients": quantity_each + (c.quantity % len(locs) if i == len(locs)-1 else 0),
                             "hampers": quantity_each + (c.quantity % len(locs) if i == len(locs)-1 else 0),
                             "vendor": vendor["name"], "dispatch_date": dispatch.isoformat(),
                             "delivery_date": estimated.isoformat(),
                             "freight_emissions": round(quantity_each * hamper.carbon_kg * .035, 2),
                             "deadline_status": "On time" if estimated <= deadline else "At risk"})
    return {"campaign": c.dict(), "hamper": hamper.dict() if hamper else None,
            "items": [x.dict() for x in items],
            "destinations": destinations,
            "budget_total": c.budget_per_unit * c.quantity,
            "campaign_cost": c.total_cost,
            "savings": c.budget_per_unit * c.quantity - c.total_cost,
            "timeline": [{"name": "Personalize", "status": "Done"}, {"name": "ESG verify", "status": "Done"},
                         {"name": "Procure (RFQ)", "status": "Current"}, {"name": "Recipient confirm", "status": "Pending"},
                         {"name": "Dispatch", "status": "Pending"}, {"name": "Deliver", "status": "Pending"},
                         {"name": "Report", "status": "Pending"}]}


@app.post("/api/campaign/{campaign_id}/status")
def update_status(campaign_id: str, payload: dict, session: Session = Depends(session_dep)):
    c = session.exec(select(Campaign).where(Campaign.campaign_key == campaign_id)).first()
    if not c:
        raise HTTPException(404)
    c.status = payload.get("status", c.status)
    audit(session, "admin", "update_status", campaign_id, {"status": c.status})
    session.commit()
    return c.dict()


@app.post("/api/personalize")
def personalize(payload: dict, session: Session = Depends(session_dep)):
    campaign_key = payload.get("campaign_key")
    locations = payload.get("locations", ["Chennai", "Bangladesh", "Mumbai"])
    recipients = session.exec(select(Recipient).where(Recipient.region.in_(locations))).all()
    cohorts: Dict[str, int] = {}
    for recipient in recipients:
        key = f"{recipient.diet}-{recipient.region}"
        cohorts[key] = cohorts.get(key, 0) + 1
    tokens = []
    for cohort, count in cohorts.items():
        raw = SERIALIZER.dumps({"cohort": cohort, "campaign": campaign_key or "GV-DEMO"})
        token = raw
        expires = datetime.now(timezone.utc) + timedelta(days=30)
        session.add(PortalToken(token=token, campaign_key=campaign_key or "GV-DEMO",
                                cohort=cohort, expires_at=expires))
        tokens.append({"token": token, "cohort": cohort, "recipient_count": count,
                       "portal_url": f"/portal/{token}"})
    session.commit()
    return {"cohorts": cohorts, "micro_portals": tokens, "responses": {"confirm": 0, "customize": 0, "decline": 0}}


@app.get("/api/rfq")
def rfq(campaign: Optional[str] = None, weights: Optional[str] = None,
        session: Session = Depends(session_dep)):
    weight_map = {"price": 40, "lead": 30, "esg": 30}
    if weights:
        try:
            weight_map.update(json.loads(weights))
        except Exception:
            pass
    vendors = load("vendors")
    quotes = []
    distances = {"Chennai": 0, "Bangalore": 292, "Mumbai": 1034, "Delhi": 1750, "Coimbatore": 430}
    for vendor in vendors:
        city = vendor["city"]
        price_score = 100 * (1 - (vendor["price_index"] - .90))
        lead_score = max(0, 100 - vendor["lead_time_days"] * 8)
        esg_score_value = vendor["esg_rating"]
        weighted = (price_score * weight_map["price"] + lead_score * weight_map["lead"] +
                    esg_score_value * weight_map["esg"]) / 100
        freight = {dest: round(distances.get(dest, 500) * vendor["price_index"] * .018, 2)
                   for dest in ["Chennai", "Bangalore", "Mumbai", "Delhi", "Coimbatore"]}
        quotes.append({"vendor_id": vendor["id"], "vendor": vendor["name"], "city": city,
                       "price": round(1000 * vendor["price_index"]), "lead_time": vendor["lead_time_days"],
                       "esg": vendor["esg_rating"], "weighted_score": round(weighted, 1),
                       "freight": freight, "expires_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()})
    quotes.sort(key=lambda q: -q["weighted_score"])
    return {"quotes": quotes, "regional_split": {"Chennai": 34, "Bangalore": 33, "Mumbai": 33},
            "savings_inr": 42000, "weights": weight_map}


@app.post("/api/vendor/stockout")
def stockout(payload: dict, session: Session = Depends(session_dep)):
    products = load("products")
    sku = payload.get("sku_id")
    source = next((p for p in products if p["id"] == sku), random.choice(products))
    required_diets = set(payload.get("diet_rules", []))
    allergens = set(payload.get("allergens", []))
    region = payload.get("region", "Chennai")
    esg_threshold = float(payload.get("esg_threshold", 60))
    substitutes = []
    for p in products:
        if p["id"] == source["id"] or p["category"] != source["category"]:
            continue
        if p["region_stock"].get(region, 0) < 20:
            continue
        if required_diets and not required_diets.issubset(set(p["diet_tags"])):
            continue
        if allergens.intersection(set(p.get("allergens", []))):
            continue
        score = esg_score(p)
        if score < esg_threshold:
            continue
        if p["lead_time_days"] > int(payload.get("available_days", 10)):
            continue
        substitutes.append(dict(p, esg_score=score,
                                approved=False,
                                carbon_delta_kg=round(p["carbon_kg"] - source["carbon_kg"], 3)))
    substitutes.sort(key=lambda p: (abs(p["price"] - source["price"]), -p["esg_score"], p["carbon_kg"]))
    return {"stockout": source, "impact_days": payload.get("delay_days", 3),
            "substitutes": substitutes[:5]}


@app.post("/api/substitution/approve")
def approve_substitution(payload: dict, session: Session = Depends(session_dep)):
    campaign_key = payload.get("campaign_key", "GV-DEMO")
    before = payload["before"]
    after = payload["after"]
    event = SubstitutionEvent(campaign_key=campaign_key, sku_from=payload.get("sku_from", ""),
                              sku_to=payload.get("sku_to", ""), before_json=json.dumps(before),
                              after_json=json.dumps(after))
    session.add(event)
    audit(session, "admin", "approve_substitution", campaign_key,
          {"sku_from": payload.get("sku_from"), "sku_to": payload.get("sku_to")})
    session.commit()
    return {"ok": True, "before": before, "after": after, "replanned": True}


@app.get("/api/substitutions")
def substitutions(campaign: Optional[str] = None, session: Session = Depends(session_dep)):
    stmt = select(SubstitutionEvent)
    if campaign:
        stmt = stmt.where(SubstitutionEvent.campaign_key == campaign)
    rows = session.exec(stmt.order_by(SubstitutionEvent.created_at.desc())).all()
    return {"items": [r.dict() for r in rows], "total": len(rows)}


@app.get("/api/predictive")
def predictive(session: Session = Depends(session_dep)):
    campaign_count = len(session.exec(select(Campaign)).all())
    calendar_rows = load("calendar")
    hris_rows = load("hris_events")
    milestones = [{"month": d["date"][:7], "name": d["name"], "region": d["region"],
                   "quantity": 500, "budget": 500000, "status": "Draft"} for d in calendar_rows]
    milestones += [{"month": f"2027-{m['month']:02d}", "name": "Employee Milestone",
                    "region": "All", "quantity": m["quantity"],
                    "budget": m["quantity"] * m["budget"], "status": "Draft"}
                   for m in hris_rows[:12]]
    milestones.sort(key=lambda x: x["month"])
    return {"milestones": milestones, "persisted_campaigns": campaign_count}


@app.get("/api/dashboard")
def dashboard(session: Session = Depends(session_dep)):
    campaigns = session.exec(select(Campaign)).all()
    responses = session.exec(select(RecipientResponse)).all()
    optins = session.exec(select(CircularOptIn)).all()
    qr_packages = session.exec(select(QRPackage)).all()
    budget = sum(c.budget_per_unit * c.quantity for c in campaigns)
    used = sum(c.total_cost for c in campaigns)
    confirms = sum(1 for r in responses if r.action == "confirm")
    return {"active_campaigns": len(campaigns),
            "budget_used": round(used, 2), "budget_available": round(budget - used, 2),
            "carbon_saved": round(sum(max(0, c.carbon_kg * .35) for c in campaigns), 2),
            "waste_avoided": round(sum(o.waste_avoided_kg for o in optins), 2),
            "opt_in_rate": round((len(optins) / max(len(qr_packages), 1)) * 100, 1),
            "confirmation_rate": round((confirms / max(len(responses), 1)) * 100, 1),
            "campaigns": [c.dict() for c in campaigns]}


@app.post("/api/circular/qr")
def circular(payload: dict, session: Session = Depends(session_dep)):
    quantity = int(payload.get("quantity", 500))
    campaign_key = payload.get("campaign_key", "GV-DEMO")
    package_ids = []
    batch_id = f"BATCH-{uuid.uuid4().hex[:10].upper()}"
    for _ in range(min(quantity, 500)):
        package_id = f"GV-{uuid.uuid4().hex[:12].upper()}"
        package_ids.append(package_id)
        session.add(QRPackage(package_id=package_id, batch_id=batch_id, campaign_key=campaign_key))
    session.commit()
    qr_url = f"http://localhost:5173/recycle/{package_ids[0]}"
    img = qrcode.make(qr_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_value = base64.b64encode(buf.getvalue()).decode()
    session.add(CircularOptIn(campaign_key=campaign_key, package_count=quantity,
                              opt_in=payload.get("opt_in", True),
                              waste_avoided_kg=round(quantity * .18, 1)))
    session.commit()
    return {"qr_data_uri": "data:image/png;base64," + qr_value,
            "package_count": quantity, "batch_id": batch_id,
            "unredeemed": quantity, "waste_avoided_kg": round(quantity * .18, 1),
            "buyback_credits": quantity * 35, "package_id": package_ids[0]}


@app.post("/api/circular/opt-in")
def circular_opt_in(payload: dict, session: Session = Depends(session_dep)):
    session.add(CircularOptIn(campaign_key=payload.get("campaign_key", "GV-DEMO"),
                              package_count=int(payload.get("quantity", 0)),
                              opt_in=bool(payload.get("opt_in", False)),
                              waste_avoided_kg=round(int(payload.get("quantity", 0)) * .18, 1)))
    session.commit()
    return {"verified": True, "unredeemed_prevented": payload.get("quantity", 0),
            "opt_in": payload.get("opt_in", False)}


@app.get("/api/recycle/{package_id}")
def recycle_page(package_id: str, session: Session = Depends(session_dep)):
    package = session.exec(select(QRPackage).where(QRPackage.package_id == package_id)).first()
    if not package:
        raise HTTPException(404, "Unknown package")
    partners = [{"name": "ReCircle Chennai", "city": "Chennai"},
                {"name": "Saahas Zero Waste", "city": "Bangalore"},
                {"name": "GoRewise", "city": "Mumbai"},
                {"name": "Hasiru Dala", "city": "Bangalore"}]
    return {"package_id": package.package_id, "batch_id": package.batch_id,
            "scans": package.scans, "claimed": package.claimed,
            "partners": partners, "buyback_credit": 35}


@app.post("/api/recycle/{package_id}/scan")
def recycle_scan(package_id: str, session: Session = Depends(session_dep)):
    package = session.exec(select(QRPackage).where(QRPackage.package_id == package_id)).first()
    if not package:
        raise HTTPException(404, "Unknown package")
    package.scans += 1
    session.commit()
    return {"package_id": package_id, "scans": package.scans}


@app.post("/api/recycle/{package_id}/claim")
def recycle_claim(package_id: str, session: Session = Depends(session_dep)):
    package = session.exec(select(QRPackage).where(QRPackage.package_id == package_id)).first()
    if not package:
        raise HTTPException(404)
    if package.claimed:
        raise HTTPException(409, "Buy-back credit already claimed")
    package.claimed = True
    session.commit()
    return {"ok": True, "credit": 35}


@app.post("/api/portal/response")
def portal_response(payload: dict, session: Session = Depends(session_dep)):
    action = payload.get("action", "confirm")
    token = payload.get("token", "")
    if action not in {"confirm", "swap", "decline"}:
        raise HTTPException(422, "Invalid recipient response")
    portal = session.exec(select(PortalToken).where(PortalToken.token == token)).first()
    if token and (not portal or portal.revoked or portal.used):
        raise HTTPException(401, "Portal token invalid, expired or already used")
    if portal:
        if datetime.now(timezone.utc) > portal.expires_at:
            raise HTTPException(401, "Portal token expired")
        portal.used = True
    response = RecipientResponse(campaign_key=payload.get("campaign_key", "GV-DEMO"),
                                 token=token, action=action, reason=payload.get("reason", ""))
    session.add(response)
    audit(session, "recipient", "portal_response", payload.get("campaign_key", "GV-DEMO"),
          {"action": action})
    session.commit()
    return {"ok": True, "action": action, "reason": payload.get("reason", "")}


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/api/admin/login")
def admin_login(body: LoginRequest):
    if body.username != ADMIN_USER or body.password != ADMIN_PASSWORD:
        raise HTTPException(401, "Invalid credentials")
    token = jwt.encode({"sub": body.username, "exp": datetime.now(timezone.utc) + timedelta(hours=8),
                        "role": "admin"}, JWT_SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}


def require_admin(request: Request):
    auth = request.headers.get("authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Admin authentication required")
    try:
        payload = jwt.decode(auth[7:], JWT_SECRET, algorithms=["HS256"])
        if payload.get("role") != "admin":
            raise HTTPException(403, "Admin role required")
    except JWTError:
        raise HTTPException(401, "Invalid or expired admin token")


@app.post("/api/admin/reset")
def reset_seed(request: Request, session: Session = Depends(session_dep)):
    require_admin(request)
    generate = DATA_DIR / "generate_data.py"
    exec(generate.read_text(), {"__file__": str(generate)})
    audit(session, "admin", "reset_seed", "data", {})
    session.commit()
    return {"ok": True, "message": "Mock data regenerated"}


@app.post("/api/images/hamper/{option_id}")
def hamper_image_generate(option_id: str, payload: dict):
    from app.image_service import generate_hamper_image
    path = generate_hamper_image(option_id, payload.get("name", "GIFTVERSE Hamper"),
                                 payload.get("items", []))
    return {"image_url": f"/static/images/hampers/{option_id}.svg"}


@app.get("/api/images/hamper/{option_id}")
def hamper_image_get(option_id: str, name: str = "GIFTVERSE Hamper"):
    from app.image_service import generate_hamper_image
    path = DATA_DIR / "images" / "hamper" / f"{option_id}.svg"
    if not path.exists():
        path = DATA_DIR / "images" / "hampers" / f"{option_id}.svg"
    if not path.exists():
        path = generate_hamper_image(option_id, name, [])
    return FileResponse(path, media_type="image/svg+xml")


@app.get("/static/images/products/{filename}")
def product_image(filename: str):
    sku = filename.rsplit(".", 1)[0]
    real_jpg = DATA_DIR / "images" / "real" / f"{sku}.jpg"
    real_png = DATA_DIR / "images" / "real" / f"{sku}.png"
    if real_jpg.exists():
        return FileResponse(real_jpg, media_type="image/jpeg")
    if real_png.exists():
        return FileResponse(real_png, media_type="image/png")
    generated = DATA_DIR / "images" / "products" / f"{sku}.svg"
    if not generated.exists():
        from app.image_service import generate_product_image
        generated = generate_product_image(sku, "Gift Product", "organic", ["veg"])
    return FileResponse(generated, media_type="image/svg+xml")


if STATIC_DIR.exists():
    app.mount("/static/images", StaticFiles(directory=STATIC_DIR), name="static-images")
