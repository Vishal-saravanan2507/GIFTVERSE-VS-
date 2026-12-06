# GIFTVERSE AI

GIFTVERSE AI is a React + FastAPI monorepo for end-to-end sustainable corporate gifting.

## Setup

```bash
cd frontend
npm install
cd ../backend
python -m pip install -r requirements.txt
```

Create a local environment file:

```bash
copy .env.example .env
```

## Run

From the project root:

```bash
npm start
```

The frontend runs at `http://localhost:5173` and the API at `http://localhost:8000`.

## Demo

1. Open `/brief`.
2. Use: `Prepare 500 Diwali hampers under 1000 rupees each for Chennai, Bangalore and Mumbai, vegetarian options, eco-friendly products, deliver by Oct 25`
3. Review the parsed constraints and generate hampers.
4. Compare options, approve one, and open `/procurement`.
5. In `/resilience`, simulate a stockout and approve a substitute.
6. Open `/portal/gv-demo` and confirm the recipient response.
7. Visit `/circular` for QR and waste impact, then `/dashboard` for the final report.

## Image generation

```bash
python data/generate_images.py
```

Generated SVG product illustrations are written to `data/images/products/`. Real photos may be placed at `data/images/real/{SKU}.jpg` or `{SKU}.png` and override generated artwork.

## Database migration

```bash
cd backend
alembic -c ../alembic.ini upgrade head
```

The SQLite database is created and seeded automatically at first startup.
