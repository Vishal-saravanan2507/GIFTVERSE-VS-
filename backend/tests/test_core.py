import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
import json
from fastapi.testclient import TestClient
from app.main import app, esg_score, optimize, stockout, session_dep
from app.image_service import generate_product_image

def test_esg_scoring():
    p={"certifications":["FSSAI","Organic India"],"carbon_kg":.2}
    score=esg_score(p)
    assert 0 <= score <= 100

def test_optimizer_respects_budget_weight_and_diet():
    result=optimize({"budget_per_unit":500,"diet_rules":["veg"]})
    for option in result["options"]:
        assert option["cost"] <= 500
        assert option["weight_g"] <= 3000

def test_substitution_returns_alternatives():
    result=stockout({"sku_id":"SKU0001","delay_days":3})
    assert len(result["substitutes"]) > 0

def test_every_product_has_generated_image():
    products=json.loads((Path(__file__).parents[2]/"data"/"products.json").read_text())
    for product in products:
        path=generate_product_image(product["id"],product["name"],product["category"],product["diet_tags"])
        assert path.exists()

def test_pagination_and_approval():
    client=TestClient(app)
    products=client.get("/api/products?page=1&page_size=10")
    assert products.status_code==200
    assert products.json()["page_size"]==10
    data=client.post("/api/optimize",json={"quantity":500,"budget_per_unit":1000,"diet_rules":["veg"],"locations":["Chennai","Bangalore","Mumbai"],"max_weight_g":3000,"deadline":"2027-10-25"}).json()
    approval=client.post("/api/campaign/approve",json={"hamper":data["options"][0],"brief":{"quantity":500,"budget_per_unit":1000,"locations":["Chennai","Bangalore","Mumbai"],"diet_rules":["veg"],"deadline":"2027-10-25","occasion":"Diwali"}})
    assert approval.status_code==200
    campaign_id=approval.json()["campaign_id"]
    detail=client.get(f"/api/campaign/{campaign_id}")
    assert detail.status_code==200
    assert len(detail.json()["destinations"])==3
