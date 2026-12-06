import json, random
from pathlib import Path

random.seed(42)
root = Path(__file__).parent

vendors = [
    {"id":"V001","name":"Palmyra Pantry","city":"Chennai","price_index":0.96,"lead_time_days":4,"esg_rating":92,"stock_levels":{"organic":88,"millets":76,"snacks":95},"certifications":["FSSAI","Organic India"]},
    {"id":"V002","name":"Nilgiri Naturals","city":"Bangalore","price_index":1.02,"lead_time_days":3,"esg_rating":88,"stock_levels":{"coffee":82,"tea":91,"bamboo":74},"certifications":["B Corp","FSSAI"]},
    {"id":"V003","name":"Konkan Craft Collective","city":"Mumbai","price_index":1.05,"lead_time_days":5,"esg_rating":90,"stock_levels":{"spices":84,"handloom":68,"plants":79},"certifications":["Fair Trade","FSC"]},
    {"id":"V004","name":"Punjab Earth Foods","city":"Delhi","price_index":0.98,"lead_time_days":6,"esg_rating":82,"stock_levels":{"organic":91,"spices":86},"certifications":["FSSAI","Organic India"]},
    {"id":"V005","name":"Cauvery Circular Works","city":"Coimbatore","price_index":0.93,"lead_time_days":4,"esg_rating":95,"stock_levels":{"bamboo":96,"steel":88,"stationery":82},"certifications":["FSC","B Corp"]},
]
for i in range(6,13):
    city = ["Chennai","Bangalore","Mumbai","Delhi","Coimbatore","Chennai","Bangalore"][i-6]
    vendors.append({"id":f"V{i:03d}","name":f"Artisan Source {i}","city":city,"price_index":round(random.uniform(.91,1.09),2),"lead_time_days":random.randint(3,7),"esg_rating":random.randint(76,94),"stock_levels":{"all":random.randint(65,98)},"certifications":random.sample(["FSSAI","Organic India","Fair Trade","FSC","B Corp"],2)})

categories = [
    ("Millets","millets"),("Organic Foods","organic"),("Snacks","snacks"),("Coffee & Tea","coffee"),
    ("Spices","spices"),("Bamboo & Steel","bamboo"),("Eco Stationery","stationery"),("Plants","plants"),("Handloom","handloom")
]
names = {
"millets":"Pearl Millet","organic":"Organic Cashew","snacks":"Jaggery Nut Bar","coffee":"Coorg Coffee",
"spices":"Sattva Spice Blend","bamboo":"Bamboo Desk Set","stationery":"Recycled Notebook","plants":"Terracotta Herb","handloom":"Handloom Cotton Pouch"}
products=[]
for i in range(1,97):
    _, slug = categories[(i-1)%len(categories)]
    cat = slug if slug!="bamboo" else "bamboo"
    base = {"millets":380,"organic":620,"snacks":240,"coffee":480,"spices":320,"bamboo":550,"stationery":290,"plants":350,"handloom":410}[slug]
    green_claim = slug in {"millets","bamboo","stationery","plants","organic"}
    products.append({
        "id":f"SKU{i:04d}","name":f"{names[slug]} {i}","category":cat,"price":round(base*random.uniform(.85,1.25)/10)*10,
        "weight_g":random.choice([80,120,150,200,250,350,500]),
        "diet_tags":random.choice([["veg"],["veg","vegan"],["veg","vegan","gluten-free"],["veg","diabetic-friendly"]]),
        "region_stock":{"Chennai":random.randint(20,300),"Bangalore":random.randint(20,300),"Mumbai":random.randint(20,300),"Delhi":random.randint(20,300),"Coimbatore":random.randint(20,300)},
        "vendor_id":random.choice(vendors)["id"],"lead_time_days":random.randint(2,8),
        "carbon_kg":round(random.uniform(.08,.9),2),
        "certifications":(["FSSAI","Organic India"] if slug in {"organic","millets"} else ["FSC","Fair Trade"] if slug in {"bamboo","stationery","handloom"} else ["FSSAI"]),
        "image_placeholder":f"https://placehold.co/600x600/e8eddf/2f4a36?text={names[slug].replace(' ','+')}",
        "image_url":f"/static/images/products/SKU{i:04d}.svg",
        "green_claim":green_claim
    })

certifications=[
    {"name":"B Corp","issuer":"B Lab","valid_until":"2027-06-30","scope":"Organization"},
    {"name":"FSC","issuer":"Forest Stewardship Council","valid_until":"2027-03-31","scope":"Wood & paper"},
    {"name":"Fair Trade","issuer":"Fairtrade International","valid_until":"2026-12-31","scope":"Producer"},
    {"name":"Organic India","issuer":"APEDA","valid_until":"2027-09-30","scope":"Organic food"},
    {"name":"FSSAI","issuer":"FSSAI India","valid_until":"2028-02-28","scope":"Food safety"},
]

employees=[{"cohort_id":f"C{(i%24)+1:03d}","role":random.choice(["Engineer","Manager","Sales","Operations","Finance"]),"region":random.choice(["Chennai","Bangalore","Mumbai","Delhi","Coimbatore"]),"lifestyle":random.choice(["Active","Traditional","Minimal","Eco-conscious"]),"diet":random.choice(["veg","vegan","gluten-free","diabetic-friendly"])} for i in range(1000)]

calendar=[
    {"name":"Pongal","date":"2027-01-14","region":"Chennai"},
    {"name":"Holi","date":"2027-03-02","region":"All"},
    {"name":"Eid","date":"2027-03-11","region":"All"},
    {"name":"Onam","date":"2027-08-25","region":"South"},
    {"name":"Diwali","date":"2027-10-19","region":"All"},
    {"name":"Christmas","date":"2027-12-25","region":"All"},
]
hris=[{"type":random.choice(["onboarding","anniversary","client renewal"]),"month":random.randint(1,12),"quantity":random.randint(20,500),"budget":random.randint(700,1800)} for _ in range(80)]

for name,data in [("vendors",vendors),("products",products),("certifications",certifications),("employees",employees),("calendar",calendar),("hris_events",hris)]:
    (root/f"{name}.json").write_text(json.dumps(data,indent=2),encoding="utf-8")

print(f"Generated {len(products)} products, {len(vendors)} vendors, {len(employees)} employees")
