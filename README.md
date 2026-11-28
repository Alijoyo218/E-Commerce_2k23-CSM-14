# StrideVault — Footwear E-Commerce Catalog Engine

**Course:** E-Commerce  
**Sprint 2 Theme:** Turn the Sprint 1 architecture and Week 3 catalog model into a reliable database foundation.  
**Student Name:** Ali Joyo  
**Roll No:** 2K23/CSM/14  
**Department:** Computer Science / Artificial Intelligence, Institute of Mathematics & Computer Science, University of Sindh, Jamshoro.  

---

## 1. Project Overview

StrideVault is a high-performance e-commerce catalog platform designed specifically for the athletic and casual footwear market. Sprint 2 delivers the core **Catalog Data Foundation**, implementing:
* Multi-level hierarchical category tree with cycle-prevention and slug integrity.
* Product entity and lifecycle state management (Draft, Published, Archived) with canonical category assignment.
* Variant dimensions (e.g., Shoe Size US, Colorway) and materialized concrete SKUs.
* Enforced variant combinations (omitting missing size/color combinations rather than faking zero-stock SKUs).
* Integer-minor-unit pricing (e.g. cents) and non-negative stock constraints enforced directly at the SQL engine level.
* Authenticated administrative CRUD API endpoints guarded by role-based access control (RBAC).

---

## 2. Local Setup & Quickstart

### Prerequisites
* **Python:** 3.10+ (tested on Python 3.14)
* **Node.js:** v18+ (for Next.js frontend integration in future sprints)

### Installation
1. Clone the repository and navigate into the root directory:
   ```bash
   cd ALI_ECO
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Environment Variables:
   Copy the example configuration to `.env`:
   ```bash
   copy .env.example .env
   ```
   > **Note on Secret Hygiene:** Secrets (such as production database passwords or JWT private keys) are never committed to version control. The application loads environment variables via `app.config.Settings`.

---

## 3. Database Initialization & Seeding

Run the reproducible catalog seed script to initialize the tables and populate representative footwear data:
```bash
python scripts/seed.py
```
This sets up:
* Two levels in the category tree (`Men's Footwear` -> `Road Running Shoes`, `Women's Footwear` -> `Lifestyle & Casual Sneakers`).
* Three products (`StrideFlow CloudRunner Carbon`, `AeroTempo Elite Marathoner`, `NovaStride Urban Retro Sneaker`).
* 6 genuine sellable SKUs and demonstrations of CAT-04 (intentionally omitted invalid combinations).
* Product media assets and RBAC administrative credentials.

---

## 4. Running the Admin Walkthrough Demo

Execute the administrative lifecycle walkthrough (creating category, product, variant, SKU, updating stock/price, publishing, and querying):
```bash
python scripts/demo_walkthrough.py
```

---

## 5. Running Automated Tests

Run the complete test suite with `pytest`:
```bash
pytest -v
```
All 28 tests cover:
* Category CRUD, slugs, and hierarchical cycle prevention.
* Product CRUD, uniqueness, and publication requirements.
* Variant/SKU combination validity (CAT-04), non-negative price, and non-negative stock.
* Database engine-level constraints (foreign key cascades/restricts and check constraints).
* Administrative authentication and authorization (401 Unauthorized / 403 Forbidden).

---

## 6. Running the Development Server

Start the FastAPI application with live reload:
```bash
uvicorn app.main:app --reload --port 8000
```
Interactive API documentation will be available at:
* **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
