# GIFTVERSE AI — Project Report

## 1. Project Overview

GIFTVERSE AI is a full-stack sustainable corporate gifting platform covering the complete campaign lifecycle:

1. Parse a gifting brief.
2. Create anonymized recipient cohorts.
3. Verify product ESG claims.
4. Generate three ranked hamper options.
5. Compare vendor quotes.
6. Simulate a stockout.
7. Recommend substitutes.
8. Forecast future gifting milestones.
9. Accept recipient confirmations, swaps or declines.
10. Generate circular-economy QR codes.
11. Report budget and environmental impact.

### Technology

- React, TypeScript and Vite
- React Router
- Recharts
- Tailwind CSS integration
- FastAPI
- Pydantic
- SQLModel dependency
- SQLite-ready architecture
- Python QR and PDF libraries
- Mock JSON datasets
- Single-command development launcher

---

## 2. Repository Layout

```text
GIFTVERSE VS/
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   ├── main.tsx
│   │   ├── styles.css
│   │   └── styles/tokens.css
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── tests/test_core.py
│   └── requirements.txt
├── data/
│   ├── generate_data.py
│   ├── products.json
│   ├── vendors.json
│   ├── certifications.json
│   ├── employees.json
│   ├── calendar.json
│   └── hris_events.json
├── .env.example
├── package.json
├── run.js
└── README.md
```

### Main implementation files

- [Frontend application](./frontend/src/App.tsx)
- [Frontend API client](./frontend/src/api.ts)
- [Backend API](./backend/app/main.py)
- [Data generator](./data/generate_data.py)
- [Design tokens](./frontend/src/styles/tokens.css)
- [Setup guide](./README.md)

---

## 3. Frontend Pages

### `/` — Landing

- Kotravai x GIFTVERSE AI branding
- Natural earthy visual style
- Eight-step gifting journey
- Campaign impact counters
- Primary and secondary calls to action
- Header and footer navigation

The eight steps are Brief, Personalize, ESG, Optimize, Procure, Confirm, Deliver and Report.

### `/brief` — Campaign Brief

- Chat-style natural-language input
- Brief parsing
- Editable quantity
- Editable budget
- Editable occasion
- Editable deadline
- Editable maximum weight
- Location chips
- Dietary chips
- AI confidence indicator
- Generate Hampers action

Example:

```text
Prepare 500 Diwali hampers under 1000 rupees each for Chennai,
Bangalore and Mumbai, vegetarian options, eco-friendly products,
deliver by Oct 25
```

### `/hampers` — Hamper Options

Displays three ranked options, including:

- Option name
- Rank
- Estimated cost
- Weight
- Carbon estimate
- ESG score
- Selected products
- Product images
- Approval action
- Comparison metadata

### `/esg` — ESG Intelligence

- Average ESG score
- Projected Scope 3 estimate
- Verified SKU count
- Product ESG register
- Certification list
- Carbon estimate
- Greenwashing status
- CSV export
- PDF export

### `/procurement` — RFQ and Procurement

- Vendor quote table
- Vendor location
- Unit price
- Lead time
- ESG rating
- Freight savings
- Price, lead-time and ESG weighting sliders
- Regional split chart
- Regional distribution for Chennai, Bangalore and Mumbai

### `/resilience` — Stockout Simulation

- Enter a simulated SKU
- Trigger stockout or delay
- View timeline impact
- Inspect substitute products
- Compare replacement price
- Compare replacement weight
- Compare substitute ESG score
- Approve substitution
- View re-plan confirmation

### `/calendar` — Predictive Gifting

- Twelve-month display
- Indian festival milestones
- HRIS milestone entries
- Draft campaign indicators
- Quantity and budget estimates
- Regional applicability
- Month navigation

### `/portal/:token` — Recipient Micro-Portal

- Mobile-first branded layout
- No personal identity fields
- Confirm selection
- Swap products
- Decline with optional reason
- Secure token displayed for demonstration

### `/circular` — Circular Gifting

- Package QR preview
- Recycling destination concept
- Verified partner list
- Package count
- Waste avoided
- Buy-back credits
- Unredeemed shipment count
- Dispatch opt-in messaging

### `/dashboard` — Campaign Dashboard

- Active campaigns
- Budget used
- Carbon saved
- Waste avoided
- Opt-in rate
- Monthly budget chart
- Carbon trend chart

### `/admin` — Administration

- Seed reset
- Product catalog summary
- Vendor network summary
- Catalog management entry point
- Vendor management entry point

---

## 4. Shared UI Components

The application reuses:

- Header
- Footer
- Campaign stepper
- Stat cards
- Status badges
- Toast notifications
- Data tables
- Hamper cards
- QR preview
- Vendor weighting sliders
- Recharts containers
- Product placeholder cards
- Loading states
- Empty states

Campaign stepper:

```text
Brief > Personalize > ESG > Optimize > Procure > Confirm > Deliver > Report
```

---

## 5. Design System

The visual direction is warm, natural and traditionally Indian-organic.

### Colors

| Token | Use |
|---|---|
| Forest green | Primary brand and actions |
| Dark forest | Footer and active states |
| Sage green | Secondary accent |
| Leaf green | Natural success |
| Cream | Page background |
| Sand | Secondary surfaces |
| Clay brown | Occasion and accent |
| Gold | Highlight and status |
| Ink | Main text |
| Muted | Secondary text |

### Typography

- Serif headings: Georgia
- Interface: Inter or Segoe UI
- Rounded cards
- Spacious layouts
- Serif campaign headings
- Pill-shaped buttons
- Soft product and card shadows

Because the Kotravai domain returned a Hostinger parked page, the requested earthy fallback style was used.

---

## 6. Seed Data

### Products

96 SKUs across:

- Organic foods
- Millets
- Snacks
- Coffee and tea
- Spices
- Bamboo and steel
- Eco stationery
- Plants
- Handloom

Fields include SKU, name, category, INR price, weight, diet tags, regional stock, vendor, lead time, carbon, certifications, image placeholder and green claim status.

### Vendors

12 vendors across:

- Chennai
- Bangalore
- Mumbai
- Delhi
- Coimbatore

Fields include vendor identity, price index, lead time, ESG rating, stock levels and certifications.

### Certifications

- B Corp
- FSC
- Fair Trade
- Organic India
- FSSAI

Each includes issuer, validity date and scope.

### Employees

1,000 anonymized recipient records containing only:

- Cohort ID
- Role
- Region
- Lifestyle
- Diet

No names or personal contact information are included.

### Calendar

Includes Diwali, Pongal, Onam, Holi, Eid and Christmas with regional applicability.

### HRIS Events

Includes onboarding, anniversaries and client renewals with synthetic month, quantity and budget values.

---

## 7. Backend API

### Brief parsing

```text
POST /api/brief/parse
```

Returns quantity, budget, currency, occasion, locations, diet rules, sustainability rules, deadline, maximum weight and confidence.

Current parsing uses regex and keyword matching.

### Personalization

```text
POST /api/personalize
```

Builds region/diet cohorts and demo recipient portal tokens.

### ESG

```text
GET /api/esg
GET /api/esg/report
GET /api/esg/report/pdf
```

Returns ESG product scores and exports CSV or PDF Scope 3 reports.

The current ESG score combines:

- Base score
- Valid certification count
- Carbon estimate

### Hamper optimizer

```text
POST /api/optimize
```

Creates three options while checking:

- Budget
- Item count
- Maximum weight
- Basic dietary compatibility
- ESG ranking

### RFQ

```text
GET /api/rfq
```

Returns vendor quotes, regional order split and freight savings.

### Stockout

```text
POST /api/vendor/stockout
```

Returns a stockout simulation and ranked category substitutes.

### Predictive calendar

```text
GET /api/predictive
```

Returns festival and HRIS-derived draft campaigns.

### Circular module

```text
POST /api/circular/qr
POST /api/circular/opt-in
```

Generates a QR image and circular opt-in response.

### Recipient response

```text
POST /api/portal/response
```

Accepts confirm, swap or decline.

### Admin reset

```text
POST /api/admin/reset
```

Regenerates mock seed data.

---

## 8. End-to-End Demo

1. Open `http://localhost:5173/brief`.
2. Enter the Diwali gifting brief.
3. Review parsed constraints.
4. Generate hamper options.
5. Approve an option.
6. Open `/esg`.
7. Export CSV or PDF Scope 3 reports.
8. Open `/procurement`.
9. Adjust procurement ranking weights.
10. Open `/resilience`.
11. Trigger a stockout.
12. Approve a substitute.
13. Open `/portal/gv-demo`.
14. Confirm or decline the recipient response.
15. Open `/circular`.
16. Review the QR and waste impact.
17. Open `/dashboard`.
18. Review final campaign metrics.

---

## 9. Testing

Backend tests are in [backend/tests/test_core.py](./backend/tests/test_core.py).

Current coverage includes:

- ESG score range
- Hamper budget constraint
- Hamper weight constraint
- Stockout substitute availability

Current result:

```text
3 passed
```

The frontend production build passes successfully.

---

## 10. Current Strengths

- Complete navigable frontend
- Earthy and consistent visual identity
- Mobile-responsive layouts
- Realistic mock datasets
- Working end-to-end demo
- Clear frontend/backend separation
- CSV and PDF ESG exports
- QR code generation
- Reusable UI components
- Anonymized recipient model
- Regional stock and location modeling
- REST API documentation
- Automated backend tests
- Setup and run documentation

---

## 11. Known Prototype Limitations

### Database

The application currently loads JSON files directly instead of storing campaign state in a database.

Add:

- SQLModel entities
- SQLite or PostgreSQL migrations
- Persistent campaign records
- Persisted hamper approvals
- Recipient response storage
- RFQ history
- Substitution history
- Circular opt-in storage
- Pagination

### AI parsing

The brief parser uses regex and keyword fallback rather than a live LLM.

Add:

- Live API integration
- Pydantic LLM response validation
- Confidence calibration
- Prompt retry
- Source text extraction
- Cost and latency logging
- Sensitive-text redaction

### Hamper optimization

The current optimizer is greedy rather than guaranteed optimal.

Add:

- OR-Tools
- Exact knapsack or mixed-integer optimization
- Regional stock constraints
- Vendor capacity
- Lead-time cutoff validation
- Category diversity
- Carbon minimization
- Multi-cohort optimization
- Packaging weight
- Per-region quantities

### Personalization

The cohort model is basic.

Add:

- Signed portal tokens
- Expiry timestamps
- Token revocation
- Persisted recipient responses
- Swap limits
- Recipient preference history
- One-time portal access
- Aggregate opt-in reporting

### ESG

ESG scoring is heuristic.

Add:

- Certificate upload
- Issuer verification
- Certificate expiry tracking
- Evidence documents
- External verification
- Packaging emissions
- Freight emissions
- Tier 2 and Tier 3 emissions
- GHG Scope 3 category tracking
- Uncertainty ranges
- Third-party audit workflow

### Procurement

RFQ quotes are simulated.

Add:

- Real vendor invitations
- Vendor authentication
- Quote expiry
- Quote version history
- Server-side weighted ranking
- Freight-distance calculation
- Regional order optimization
- Partial orders
- Contract terms
- ERP integration

### Resilience

Substitution logic only matches category and similar price.

Add:

- Diet and allergen matching
- Regional stock matching
- ESG thresholds
- Lead-time matching
- Replacement carbon impact
- Automatic replanning
- Recipient notification
- Approval history
- Campaign owner alerts

### Circular module

The QR payload opens a demonstration URL rather than a live package workflow.

Add:

- Package identity
- Batch identity
- Scan tracking
- Real recycling page
- QR duplicate prevention
- Return verification
- Buy-back redemption
- Recycling partner payouts
- Geographic partner lookup

### Authentication

The prototype has no authentication or authorization.

Add:

- Admin login
- SSO or OAuth
- JWT sessions
- Role-based access
- Vendor accounts
- Signed recipient links
- API audit logs
- Campaign-level isolation

---

## 12. Security Improvements

Priority improvements:

- Secure CORS origins
- Validate every API body
- Encrypt sensitive campaign data
- Use Azure Key Vault or environment secret management
- Rotate API keys
- Sign recipient links
- Add rate limiting
- Limit request payload size
- Sanitize QR payloads
- Add audit logging
- Add security headers
- Hash or anonymize analytics IDs
- Add data retention policies
- Add role-based access
- Isolate vendor and recipient records

---

## 13. Performance Improvements

- Route-based code splitting
- Lazy-load Recharts
- Server-side ESG and vendor pagination
- API response caching
- Database indexes
- Search indexes
- Optimized image CDN
- API compression
- Loading skeletons
- Debounced filters
- Virtualized tables
- Background campaign calculations

---

## 14. Accessibility Improvements

- Add skip navigation
- Add visible keyboard focus rings
- Test with screen readers
- Add live regions for toast messages
- Add chart text alternatives
- Add table captions
- Trap modal focus
- Support reduced motion
- Verify all color contrast
- Add icon-only button labels
- Test at 200% and 400% zoom

---

## 15. Recommended Development Phases

### Phase 1 — Persistence

- Implement SQLModel entities
- Initialize SQLite
- Add migrations
- Persist campaigns
- Persist hampers
- Persist responses
- Persist RFQs
- Persist substitutions

### Phase 2 — Real AI

- Integrate the configured LLM
- Retain regex fallback
- Add structured validation
- Track parsing costs
- Add source text and confidence fields

### Phase 3 — Exact Optimization

- Add OR-Tools
- Add exact constraints
- Add cost breakdown
- Optimize carbon
- Optimize regional freight
- Support exact cohort quantities

### Phase 4 — Security

- Add authentication
- Add RBAC
- Sign recipient tokens
- Add audit trails
- Add rate limiting
- Add backup and recovery

### Phase 5 — Integrations

- HRIS
- ERP
- Procurement
- Vendor portals
- Logistics
- Certificate registries
- Carbon databases
- Recycling partners
- Payment or credit systems

### Phase 6 — Operations

- Structured logging
- API tracing
- Application monitoring
- Uptime checks
- Error reporting
- Campaign alerts
- WebSocket or event updates
- Data-quality monitoring

---

## 16. Recommended Test Coverage

### Frontend

- Landing navigation
- Brief parsing
- Hamper rendering
- Loading and empty states
- ESG exports
- RFQ sliders
- Stockout flow
- Recipient confirmation
- QR rendering
- Dashboard charts
- Mobile layouts
- Route handling
- API failures

### Backend

- Brief quantity parsing
- Currency parsing
- Occasion and deadline parsing
- Invalid request handling
- Budget constraints
- Weight constraints
- Diet constraints
- Regional stock constraints
- Certificate expiry
- Greenwashing detection
- Substitution matching
- Vendor ranking
- PDF generation
- CSV generation
- QR generation
- Recipient response validation
- Seed reset
- Admin authorization

---

## 17. Deployment Recommendations

Recommended Azure deployment:

- Frontend: Azure Static Web Apps or App Service
- Backend: Azure Container Apps or App Service
- Database: Azure PostgreSQL or Azure SQL
- Secrets: Azure Key Vault
- Files and images: Azure Blob Storage
- Logs: Azure Application Insights
- CDN: Azure Front Door
- Cache: Azure Managed Redis
- CI/CD: GitHub Actions
- Background processing: Azure Functions or Container Apps Jobs
- LLM gateway: Azure AI Foundry or OpenAI-compatible gateway

---

## 18. Final Assessment

GIFTVERSE AI is a strong complete interactive prototype with:

- A complete gifting journey
- Realistic mock datasets
- ESG and Scope 3 views
- RFQ and procurement concepts
- Stockout recovery
- Circular economy functionality
- Recipient portal
- Executive dashboard
- Responsive design
- Working REST API
- CSV, PDF and QR outputs

The major production priorities are:

1. Database persistence
2. Real LLM integration
3. Exact hamper optimization
4. ESG evidence verification
5. Authentication and authorization
6. Real vendor workflows
7. Persistent recipient responses
8. Signed and tracked QR codes
9. Automated route and integration tests
10. Monitoring and deployment infrastructure
