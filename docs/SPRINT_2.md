# Sprint 2 Manual & Architectural Report: Catalog Data Foundation

**Project:** StrideVault — High-Performance Footwear E-Commerce Platform  
**Course:** E-Commerce  
**Department:** Computer Science / Artificial Intelligence  
**Institution:** Institute of Mathematics & Computer Science, University of Sindh, Jamshoro  
**Student Name:** Ali Joyo  
**Roll No:** 2K23/CSM/14  
**Submission Document:** `/docs/SPRINT_2.md`  
**Sprint Duration:** 15 Calendar Days  
**Sprint Theme:** Turn the Sprint 1 architecture and Week 3 catalog model into a reliable database foundation.

---

## 1. Sprint Goal and Scope Boundary

### 1.1 Sprint Goal
> **Formal Goal:** Given a product catalog administrator, the system must persist categories, products, variants, and SKUs without losing identity, relationship, price, or inventory meaning.

Sprint 2 establishes the transactional and relational data bedrock upon which Sprint 3 (public storefront, faceted filtering, assets) and subsequent checkout workflows depend. The outcome is a verified data model, engine-level constraints, schema definitions, authenticated administrative REST APIs, representative footwear seed fixtures, and automated test coverage.

### 1.2 In-Scope Capabilities
* **Category Tree Management:** Multi-level hierarchical taxonomy with stable primary keys, unique slugs, optional parent references, and strict acyclic traversal protection (CAT-01).
* **Product Identity & Lifecycle:** Product records maintaining unique slugs, descriptive copy, technical specifications, canonical category binding, and lifecycle statuses (`draft`, `published`, `archived`) (CAT-02).
* **Variant & SKU Materialization:** Decoupling abstract shoe models into physical variant dimensions (e.g., US Shoe Size, Colorway) and distinct, sellable SKU units carrying integer-minor-unit prices, stock quantities, and active availability flags (CAT-03).
* **Variant Combination Enforcement:** Representing valid physical combinations only. Missing or unmanufactured combinations are omitted rather than created as fake or zero-stock SKUs (CAT-04).
* **Engine-Level Data Integrity:** Enforcing unique constraints, foreign key referential actions, and column-level `CHECK` constraints (e.g. non-negative stock and pricing) directly at the database engine tier (CAT-05).
* **Administrative Access Control:** Guarding all administrative write operations with role-based authentication and authorization (CAT-06).

### 1.3 Out-of-Scope Capabilities
In accordance with Section 2 of the manual, the following capabilities belong to Sprint 3 or later and are stubbed or excluded:
* Dynamic client asset uploading (Cloudinary / S3 presigned URLs).
* Public-facing multi-faceted catalog search and Elasticsearch indexing.
* Editorial publication review workflows and multi-step approvals.
* Payment gateway integrations (Stripe / PayPal live checkout).
* Real-time shipping carrier API integrations and live rates.
* Shopper checkout completion and invoice PDF generation.

---

## 2. Link to Sprint 1 Decisions: Reused & Evolved

Sprint 2 builds directly upon the architectural foundation established in `/docs/SPRINT_1.md`.

| Sprint 1 Architecture | Sprint 2 Evolution / Decision | Architectural Rationale |
| :--- | :--- | :--- |
| **Domain Scope** | Footwear Retail (Athletic running shoes, sneakers, and lifestyle footwear). | Retained. Provides complex real-world variant matrices across shoe sizes (US 7.0–13.0) and colorways. |
| **Flat `PRODUCT_VARIANTS` Table** | Split into normalized **`VARIANTS`** and **`SKUS`** tables with `ASSETS` and `SPECIFICATIONS`. | In Sprint 1, `PRODUCT_VARIANTS` combined variant definition with sellable stock. In Sprint 2, separating declared dimensions (`VARIANTS`) from sellable units (`SKUS`) allows dynamic option validation and prevents phantom SKUs. |
| **Pricing Representation** | Shifted from floating/naive decimal to **Integer Minor Units (`price_cents`)**. | Section 5 strictly mandates: *"Price must use a suitable decimal or integer-minor-unit representation; floating-point money is not acceptable."* Storing cents ($219.99 $\rightarrow$ `21999`) eliminates IEEE 754 rounding inaccuracies across currencies and tax calculations. |
| **Category Association** | Enforced **Single Canonical Category** per product with parent-child recursive tree. | Simplifies SEO canonicalization, breadcrumb paths, and eliminates duplicate tax classification conflicts. |
| **Backend & DB Stack** | FastAPI (Python 3.14 async), SQLAlchemy 2.0 ORM, and SQLite / PostgreSQL. | Continues the high-throughput async backend choice, enforcing strict Pydantic v2 schemas and native SQL engine-level constraints. |
| **Inventory Constraints** | Added SQL `CheckConstraint('stock_quantity >= 0')`. | Prevents inventory race conditions and negative administrative adjustments directly in the database. |

---

## 3. Updated Entity-Relationship Diagram (ERD) & Data Dictionary

### 3.1 Extended Sprint 2 Mermaid ERD
The diagram below reflects the full catalog foundation, linking Sprint 2 catalog entities (`CATEGORIES`, `PRODUCTS`, `VARIANTS`, `SKUS`, `ASSETS`) to Sprint 1 operational entities (`USERS`, `CART`, `CART_ITEMS`, `ORDERS`, `ORDER_ITEMS`).

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    USERS ||--|| CART : owns
    CART ||--o{ CART_ITEMS : contains
    CATEGORIES ||--o{ CATEGORIES : parent_of
    CATEGORIES ||--o{ PRODUCTS : contains
    PRODUCTS ||--o{ VARIANTS : has
    PRODUCTS ||--o{ SKUS : materializes
    PRODUCTS ||--o{ ASSETS : displays
    PRODUCTS ||--o{ CART_ITEMS : selected_as
    SKUS ||--o{ ORDER_ITEMS : sold_as
    SKUS ||--o{ ASSETS : depicts

    CATEGORIES {
        int id PK
        int parent_id FK "RESTRICT / CASCADE"
        varchar name "NOT NULL"
        varchar slug UK "NOT NULL, INDEXED"
        text description
        boolean is_active "DEFAULT TRUE"
        timestamp created_at
        timestamp updated_at
    }

    PRODUCTS {
        int id PK
        int category_id FK "RESTRICT, NOT NULL"
        varchar name "NOT NULL"
        varchar slug UK "NOT NULL, INDEXED"
        text description
        varchar status "draft | published | archived"
        json specifications "Technical specs"
        timestamp created_at
        timestamp updated_at
    }

    VARIANTS {
        int id PK
        int product_id FK "CASCADE, NOT NULL"
        varchar name "NOT NULL (e.g. Shoe_Size_US, Color)"
        json options "NOT NULL (allowed value list)"
        timestamp created_at
        timestamp updated_at
    }

    SKUS {
        int id PK
        int product_id FK "CASCADE, NOT NULL"
        varchar sku_code UK "NOT NULL, INDEXED"
        int price_cents "CHECK >= 0, NOT NULL"
        int stock_quantity "CHECK >= 0, DEFAULT 0"
        json attributes "Materialized variant map"
        boolean is_active "DEFAULT TRUE"
        timestamp created_at
        timestamp updated_at
    }

    ASSETS {
        int id PK
        int product_id FK "CASCADE, NOT NULL"
        int sku_id FK "SET NULL, NULLABLE"
        varchar storage_key_or_url "NOT NULL"
        varchar role "hero | gallery | thumbnail"
        varchar alt_text
        int sort_order "DEFAULT 0"
        timestamp created_at
    }

    USERS {
        int id PK
        varchar email UK "NOT NULL"
        varchar password_hash "NOT NULL"
        varchar role "admin | customer"
        boolean is_active "DEFAULT TRUE"
        timestamp created_at
    }

    CART {
        int id PK
        int user_id FK "CASCADE, UNIQUE"
        timestamp updated_at
    }

    CART_ITEMS {
        int id PK
        int cart_id FK "CASCADE"
        int product_id FK "RESTRICT"
        int sku_id FK "RESTRICT"
        int quantity "CHECK > 0"
    }

    ORDERS {
        int id PK
        int user_id FK "RESTRICT"
        int total_amount_cents "NOT NULL"
        varchar status "pending | paid | shipped | cancelled"
        timestamp created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK "CASCADE"
        int sku_id FK "RESTRICT"
        int quantity "CHECK > 0"
        int unit_price_cents "Frozen price at checkout"
    }
```

### 3.2 Data Dictionary & Foreign Key Policies

#### Entity: `CATEGORIES`
| Column | Type | Constraints | Description & FK Policy |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique internal surrogate identifier. |
| `parent_id` | INTEGER | FOREIGN KEY $\rightarrow$ `categories.id`, NULLABLE | Recursive self-reference. `ON DELETE RESTRICT`, `ON UPDATE CASCADE`. Prevents accidental deletion of parent categories containing sub-trees. |
| `name` | VARCHAR(100) | NOT NULL | Human-readable category title (e.g. "Road Running Shoes"). |
| `slug` | VARCHAR(120) | UNIQUE, NOT NULL, INDEXED | URL-safe kebab-case identifier (e.g. `mens-road-running`). |
| `description` | TEXT | NULLABLE | SEO and taxonomy descriptive text. |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Soft availability toggle for category branches. |
| `created_at` / `updated_at` | DATETIME | NOT NULL, UTC | Audit timestamps. |

#### Entity: `PRODUCTS`
| Column | Type | Constraints | Description & FK Policy |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique product master identifier. |
| `category_id` | INTEGER | FOREIGN KEY $\rightarrow$ `categories.id`, NOT NULL | Mandatory canonical category reference. `ON DELETE RESTRICT`, `ON UPDATE CASCADE`. Cannot delete category if products are assigned. |
| `name` | VARCHAR(200) | NOT NULL | Official marketing title of shoe model. |
| `slug` | VARCHAR(220) | UNIQUE, NOT NULL, INDEXED | Unique URL routing slug across the catalog. |
| `description` | TEXT | NULLABLE | Detailed technical copy and sales specifications. |
| `status` | VARCHAR(30) | NOT NULL, DEFAULT 'draft' | Lifecycle state: `draft`, `published`, `archived`. |
| `specifications` | JSON | NOT NULL, DEFAULT `{}` | Structured JSON attributes (drop mm, plate material, upper mesh). |
| `created_at` / `updated_at` | DATETIME | NOT NULL, UTC | Audit timestamps. |

#### Entity: `VARIANTS`
| Column | Type | Constraints | Description & FK Policy |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Variant dimension identifier. |
| `product_id` | INTEGER | FOREIGN KEY $\rightarrow$ `products.id`, NOT NULL | `ON DELETE CASCADE`, `ON UPDATE CASCADE`. Deleting product removes its variant dimensions. |
| `name` | VARCHAR(100) | NOT NULL | Dimension name: e.g. "Shoe_Size_US", "Color". |
| `options` | JSON | NOT NULL | Valid option list (e.g. `["US 9.0", "US 10.0", "US 11.5"]`). |

#### Entity: `SKUS`
| Column | Type | Constraints | Description & FK Policy |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Concrete sellable unit identifier. |
| `product_id` | INTEGER | FOREIGN KEY $\rightarrow$ `products.id`, NOT NULL | `ON DELETE CASCADE`, `ON UPDATE CASCADE`. |
| `sku_code` | VARCHAR(100) | UNIQUE, NOT NULL, INDEXED | Unique enterprise inventory tracking code (e.g., `STR-CR-BLK-090`). |
| `price_cents` | INTEGER | NOT NULL, CHECK (`price_cents >= 0`) | Price stored in integer minor units (cents). Floating-point money disallowed. |
| `stock_quantity` | INTEGER | NOT NULL, DEFAULT 0, CHECK (`stock_quantity >= 0`) | Physical on-hand stock count. Cannot become negative. |
| `attributes` | JSON | NOT NULL, DEFAULT `{}` | Concrete option key-value pair map (e.g., `{"Color": "Obsidian Black", "Shoe_Size_US": "US 10.0"}`). |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Controls SKU availability for sale. |

#### Entity: `ASSETS`
| Column | Type | Constraints | Description & FK Policy |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Media record identifier. |
| `product_id` | INTEGER | FOREIGN KEY $\rightarrow$ `products.id`, NOT NULL | `ON DELETE CASCADE`, `ON UPDATE CASCADE`. |
| `sku_id` | INTEGER | FOREIGN KEY $\rightarrow$ `skus.id`, NULLABLE | `ON DELETE SET NULL`, `ON UPDATE CASCADE`. Optionally tags an asset to a specific shoe colorway. |
| `storage_key_or_url` | VARCHAR(500) | NOT NULL | CDN URL or object storage key. |
| `role` | VARCHAR(50) | NOT NULL, DEFAULT 'gallery' | `hero`, `gallery`, `thumbnail`. |
| `alt_text` | VARCHAR(255) | NULLABLE | Accessibility and screen-reader description. |
| `sort_order` | INTEGER | NOT NULL, DEFAULT 0 | Display sequence order. |

---

## 4. Minimum Administration Contract: Route Specifications & Evidence

Every endpoint enforces authenticated administrative authorization (`Authorization: Bearer <token>` or `X-Admin-Token`). Consistent JSON responses are returned for both success and client error conditions.

| HTTP Method | Route | Description | Auth Requirement |
| :--- | :--- | :--- | :--- |
| **POST** | `/api/v1/admin/products` | Create a draft product. | Authenticated Administrator (`role=admin`) |
| **PATCH** | `/api/v1/admin/products/:id` | Update product content, specifications, or lifecycle status. | Authenticated Administrator (`role=admin`) |
| **POST** | `/api/v1/admin/products/:id/skus` | Add a validated SKU to an existing product. | Authenticated Administrator (`role=admin`) |
| **PATCH** | `/api/v1/admin/skus/:id` | Update price, stock, or active status of a SKU. | Authenticated Administrator (`role=admin`) |
| **GET** | `/api/v1/admin/products` | Return administrative product records with pagination. | Authenticated Administrator (`role=admin`) |
| **POST** | `/api/v1/admin/categories` | Create a category in the taxonomy tree. | Authenticated Administrator (`role=admin`) |
| **GET** | `/api/v1/admin/categories` | Return the full hierarchical category tree. | Authenticated Administrator (`role=admin`) |

---

### 4.1 Endpoint Details & Verified Payloads

#### Endpoint 1: `POST /api/v1/admin/categories`
* **Purpose:** Create a new category with optional parent and slug uniqueness.
* **Request Fields:** `name` (string, 1-100), `slug` (string, 1-120), `description` (optional string), `parent_id` (optional integer), `is_active` (boolean).
* **Status Codes:** `201 Created`, `400 Bad Request` (Cycle detected / invalid parent), `401 Unauthorized`, `403 Forbidden`, `409 Conflict` (Duplicate slug).
* **Live Implementation Example:**
  ```http
  POST /api/v1/admin/categories HTTP/1.1
  Host: 127.0.0.1:8000
  Authorization: Bearer [REDACTED_ADMIN_TOKEN]
  Content-Type: application/json

  {
    "name": "Trail Running Shoes",
    "slug": "trail-running-shoes",
    "description": "Rugged all-terrain running shoes with vibram lugged outsoles.",
    "parent_id": 1,
    "is_active": true
  }
  ```
  ```json
  // HTTP/1.1 201 Created
  {
    "name": "Trail Running Shoes",
    "slug": "trail-running-shoes",
    "description": "Rugged all-terrain running shoes with vibram lugged outsoles.",
    "parent_id": 1,
    "is_active": true,
    "id": 5,
    "created_at": "2026-11-28T07:51:50.857124",
    "updated_at": "2026-11-28T07:51:50.857128"
  }
  ```

#### Endpoint 2: `GET /api/v1/admin/categories`
* **Purpose:** Return the nested category hierarchy starting from root nodes down through all descendant branches.
* **Status Codes:** `200 OK`, `401 Unauthorized`, `403 Forbidden`.
* **Live Response Example:**
  ```json
  // HTTP/1.1 200 OK
  [
    {
      "name": "Men's Footwear",
      "slug": "mens-footwear",
      "parent_id": null,
      "is_active": true,
      "id": 1,
      "children": [
        {
          "name": "Road Running Shoes",
          "slug": "mens-road-running",
          "parent_id": 1,
          "is_active": true,
          "id": 3,
          "children": []
        },
        {
          "name": "Trail Running Shoes",
          "slug": "trail-running-shoes",
          "parent_id": 1,
          "is_active": true,
          "id": 5,
          "children": []
        }
      ]
    }
  ]
  ```

#### Endpoint 3: `POST /api/v1/admin/products`
* **Purpose:** Create a draft footwear product record bound to a canonical category.
* **Request Fields:** `name` (string), `slug` (string), `description` (optional string), `category_id` (integer), `status` (`draft` | `published` | `archived`), `specifications` (object).
* **Status Codes:** `201 Created`, `400 Bad Request` (Invalid category), `409 Conflict` (Duplicate slug).
* **Live Implementation Example:**
  ```http
  POST /api/v1/admin/products HTTP/1.1
  Host: 127.0.0.1:8000
  Authorization: Bearer [REDACTED_ADMIN_TOKEN]
  Content-Type: application/json

  {
    "name": "ApexTrail Mountain Grip V1",
    "slug": "apextrail-mountain-grip-v1",
    "description": "Technical mountain trail runner with rock-plate protection.",
    "category_id": 5,
    "status": "draft",
    "specifications": {
      "brand": "ApexTrail Outdoors",
      "lug_depth_mm": 5.0,
      "drop_mm": 4
    }
  }
  ```
  ```json
  // HTTP/1.1 201 Created
  {
    "id": 4,
    "category_id": 5,
    "name": "ApexTrail Mountain Grip V1",
    "slug": "apextrail-mountain-grip-v1",
    "description": "Technical mountain trail runner with rock-plate protection.",
    "status": "draft",
    "specifications": {
      "brand": "ApexTrail Outdoors",
      "lug_depth_mm": 5.0,
      "drop_mm": 4
    },
    "created_at": "2026-11-28T07:51:50.887804",
    "updated_at": "2026-11-28T07:51:50.887807",
    "variants": [],
    "skus": []
  }
  ```

#### Endpoint 4: `POST /api/v1/admin/products/:id/skus`
* **Purpose:** Add a validated SKU to an existing shoe model.
* **Validation Rules:** Validates that supplied `attributes` match declared product `VARIANTS`, ensures `sku_code` is unique across catalog, and verifies non-negative price and stock.
* **Live Implementation Example:**
  ```http
  POST /api/v1/admin/products/4/skus HTTP/1.1
  Host: 127.0.0.1:8000
  Authorization: Bearer [REDACTED_ADMIN_TOKEN]
  Content-Type: application/json

  {
    "sku_code": "APX-TRL-PNE-105",
    "price_cents": 16999,
    "stock_quantity": 20,
    "attributes": {
      "Shoe_Size_US": "US 10.5",
      "Color": "Forest Pine / Orange"
    },
    "is_active": true
  }
  ```
  ```json
  // HTTP/1.1 201 Created
  {
    "id": 7,
    "product_id": 4,
    "sku_code": "APX-TRL-PNE-105",
    "price_cents": 16999,
    "price_formatted": "$169.99",
    "stock_quantity": 20,
    "attributes": {
      "Shoe_Size_US": "US 10.5",
      "Color": "Forest Pine / Orange"
    },
    "is_active": true,
    "created_at": "2026-11-28T07:51:50.938409",
    "updated_at": "2026-11-28T07:51:50.938412"
  }
  ```

#### Endpoint 5: `PATCH /api/v1/admin/skus/:id`
* **Purpose:** Adjust SKU price in minor units, update physical inventory count, or toggle availability.
* **Live Implementation Example:**
  ```http
  PATCH /api/v1/admin/skus/7 HTTP/1.1
  Host: 127.0.0.1:8000
  Authorization: Bearer [REDACTED_ADMIN_TOKEN]
  Content-Type: application/json

  {
    "price_cents": 15999,
    "stock_quantity": 35
  }
  ```
  ```json
  // HTTP/1.1 200 OK
  {
    "id": 7,
    "product_id": 4,
    "sku_code": "APX-TRL-PNE-105",
    "price_cents": 15999,
    "price_formatted": "$159.99",
    "stock_quantity": 35,
    "attributes": {
      "Shoe_Size_US": "US 10.5",
      "Color": "Forest Pine / Orange"
    },
    "is_active": true,
    "created_at": "2026-11-28T07:51:50.938409",
    "updated_at": "2026-11-28T07:51:50.956870"
  }
  ```

#### Endpoint 6: `PATCH /api/v1/admin/products/:id`
* **Purpose:** Update product descriptive copy, category assignment, or lifecycle status.
* **Business Rule:** Rejects transitioning to `published` if product has zero sellable SKUs with `stock > 0`.
* **Live Implementation Example:**
  ```http
  PATCH /api/v1/admin/products/4 HTTP/1.1
  Host: 127.0.0.1:8000
  Authorization: Bearer [REDACTED_ADMIN_TOKEN]
  Content-Type: application/json

  {
    "status": "published"
  }
  ```
  ```json
  // HTTP/1.1 200 OK
  {
    "id": 4,
    "name": "ApexTrail Mountain Grip V1",
    "slug": "apextrail-mountain-grip-v1",
    "status": "published",
    "category_id": 5,
    "skus": [
      {
        "id": 7,
        "sku_code": "APX-TRL-PNE-105",
        "price_cents": 15999,
        "price_formatted": "$159.99",
        "stock_quantity": 35,
        "is_active": true
      }
    ]
  }
  ```

#### Endpoint 7: `GET /api/v1/admin/products`
* **Purpose:** Retrieve administrative catalog records with pagination, SKU counts, and status filters.
* **Query Parameters:** `status` (optional string), `category_id` (optional int), `page` (default 1), `limit` (default 20).
* **Live Response Example:**
  ```json
  // HTTP/1.1 200 OK
  {
    "total": 4,
    "items": [
      {
        "id": 4,
        "category_id": 5,
        "name": "ApexTrail Mountain Grip V1",
        "slug": "apextrail-mountain-grip-v1",
        "status": "published",
        "sku_count": 1,
        "created_at": "2026-11-28T07:51:50.887804",
        "updated_at": "2026-11-28T07:51:50.969768"
      }
    ]
  }
  ```

---

## 5. Data Integrity, Business Rules & Edge Cases

The following answers formalize the seven mandatory business rule questions from Section 8 of the manual, supported by concrete code references from the implementation:

### Question 1: Can a draft product have no SKU? Can a published product have no sellable SKU?
* **Draft Products:** **Yes.** When brand managers initially create a new shoe model (e.g. during preliminary copywriting and spec drafting), it starts in `draft` status with an empty SKU list (`skus: []`).
* **Published Products:** **No.** A product **cannot** be transitioned to `published` status without at least one active sellable SKU possessing physical inventory (`stock_quantity > 0`).
* **Implementation (`app/services/product_service.py`):**
  ```python
  if data.status == "published":
      sellable_skus = [s for s in product.skus if s.is_active and s.stock_quantity > 0]
      if not sellable_skus:
          raise HTTPException(
              status_code=400,
              detail={
                  "error": "CannotPublishWithoutSellableSKU",
                  "message": "Product cannot be transitioned to 'published' status without at least one active sellable SKU with stock > 0."
              }
          )
  ```

### Question 2: Is a product assigned to one canonical category, many categories, or both? Why?
* **Decision:** Assigned to **exactly one canonical category** (`category_id` is `NOT NULL` in the `products` table).
* **Rationale:** In footwear e-commerce, single canonical taxonomy prevents conflicting tax codes (e.g., standard footwear vs. safety boots), generates deterministic SEO breadcrumbs (`Men's Footwear > Road Running > StrideFlow Carbon`), avoids canonical URL duplication penalties, and simplifies inventory reporting. Multi-category merchandising (e.g., "Father's Day Sale" or "Under $150") will be handled in Sprint 3 via non-canonical merchandising tags or collections rather than compromising the primary physical taxonomy.

### Question 3: What happens when a parent category is deactivated?
* **Decision:** Deactivating a parent category (`is_active = False`) flags the parent branch as inactive. Sub-categories and products retain their canonical foreign keys, but public storefront queries filter categories using recursive active tree checks (`WHERE is_active = TRUE AND parent.is_active = TRUE`).
* **Referential Protection:** In accordance with the `ON DELETE RESTRICT` foreign key policy, a category cannot be hard-deleted if products or child categories depend on it (`HTTP 409 Conflict: CategoryNotEmpty`).

### Question 4: How is an out-of-stock SKU represented in a public response?
* **Decision:** The SKU record remains active (`is_active: true`) but reflects `stock_quantity: 0`. Public client responses serialize this with an explicit helper attribute: `"in_stock": false`, `"inventory_level": "out_of_stock"`.
* **Shopper Experience:** In footwear, customers must see that a size (e.g. US 10.5) exists for that shoe model even if temporarily sold out, allowing "Notify Me When Available" back-in-stock alerts.

### Question 5: Can two SKUs share a price? Can a SKU have a price override?
* **Shared Prices:** **Yes.** Different sizes of the same shoe model generally share the same retail price (e.g., Size US 9.0 and Size US 10.0 both cost 21,999 cents / $219.99).
* **Price Overrides:** **Yes.** Because price is stored independently at the **SKU level** (`skus.price_cents`), specialty variants (e.g., carbon-plated editions, Gore-Tex waterproof uppers, or rare colorways) can have distinct prices without altering the base product model.

### Question 6: What prevents negative stock and duplicate SKU codes?
* **Negative Stock Prevention:** Guarded by a dual-layer defense:
  1. **Pydantic Schema Validation:** `stock_quantity: int = Field(..., ge=0)`.
  2. **Database Engine Constraint:** `CheckConstraint("stock_quantity >= 0", name="check_sku_stock_non_negative")`. Even direct raw SQL updates attempting to write negative inventory fail at the engine level.
* **Duplicate SKU Code Prevention:**
  1. Application-level collision check in `ProductService.add_sku`.
  2. Database unique index `UniqueConstraint('sku_code', name='uq_sku_code')`.
  3. Custom FastAPI exception handler intercepting SQLAlchemy `IntegrityError` and returning structured `409 Conflict` client responses instead of server tracebacks (500).

### Question 7: What happens to a product referenced by a future cart or order after it is deactivated?
* **Existing Orders:** **Unaffected.** Orders store immutable frozen line items (`order_items.unit_price_cents`, `order_items.sku_id`) with foreign key `ON DELETE RESTRICT`. Historical sales records are legally preserved.
* **Active Carts:** When an administrator deactivates a product or SKU (`is_active = false`), the cart validation engine (stubbed for Sprint 3) marks the cart line item as unavailable with status `ITEM_INACTIVE` and blocks final checkout until the shopper removes the inactive pair.

---

## 6. Seed Data & Demonstration Instructions

### 6.1 Demonstration Data Structure
The seed script (`scripts/seed.py`) establishes realistic footwear fixtures:
* **Two Category Hierarchy Levels:**
  * Root: `Men's Footwear` (id: 1) $\rightarrow$ Child: `Road Running Shoes` (id: 3)
  * Root: `Women's Footwear` (id: 2) $\rightarrow$ Child: `Lifestyle & Casual Sneakers` (id: 4)
* **Three Representative Products:**
  1. `StrideFlow CloudRunner Carbon` (Road Racer with multi-variant matrix).
  2. `AeroTempo Elite Marathoner` (Ultralight racing flat).
  3. `NovaStride Urban Retro Sneaker` (Heritage leather sneaker).
* **CAT-04 Variant Combination Enforcement:**
  * Matrix: `Color` (`Obsidian Black`, `Solar Volt`) $\times$ `Shoe_Size_US` (`US 9.0`, `US 10.0`, `US 11.5`).
  * Valid Materialized SKUs: `STR-CR-BLK-090`, `STR-CR-BLK-100`, `STR-CR-VLT-100`.
  * **Intentionally Unavailable Combination:** `{"Color": "Obsidian Black", "Shoe_Size_US": "US 11.5"}` is **never created**. The system does not instantiate fake or zero-stock SKUs for unmanufactured sizes.

### 6.2 Reproducing Seed Data & Running Demo
To reproduce the seed fixtures on a clean database:
```bash
# 1. Reset and populate tables
python scripts/seed.py

# 2. Run the end-to-end admin lifecycle demonstration
python scripts/demo_walkthrough.py
```

---

## 7. Test Strategy, Command & Results

### 7.1 Automated Test Architecture
The test suite (`/tests`) runs under `pytest` with transactional SQLite in-memory static connection pooling (`StaticPool`) and foreign key enforcement (`PRAGMA foreign_keys = ON`).

Tests systematically cover:
1. **Category Hierarchy & Cycle Prevention (`tests/test_categories.py`):** Direct parent cycles ($A \rightarrow A$) and indirect ancestor loops ($A \rightarrow B \rightarrow C \rightarrow A$) are rejected with `HTTP 400 Bad Request`.
2. **Product Lifecycle & Slugs (`tests/test_products.py`):** Duplicate slug rejection (`HTTP 409 Conflict`), publication blockage when 0 sellable SKUs exist.
3. **SKUs & Valid Combinations (`tests/test_skus.py`):** SKU creation, option validation, negative price/stock rejection (`HTTP 422 Unprocessable Content`).
4. **Database-Level Data Integrity (`tests/test_data_integrity.py`):** Bypassing API layers and directly executing SQL statements against the DB session to prove that `CHECK` constraints, `UNIQUE` constraints, and `FOREIGN KEY RESTRICT` rules trigger `IntegrityError` at the database level.
5. **Authorization Security (`tests/test_authorization.py`):** Rejection of unauthenticated requests (`HTTP 401 Unauthorized`) and non-admin customer roles (`HTTP 403 Forbidden`).

### 7.2 Execution Command & Full Test Output
```bash
pytest -v
```

```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\javee\OneDrive\Desktop\ALI_ECO
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.14.2
collected 28 items

tests\test_authorization.py::test_unauthenticated_request_rejected PASSED [  3%]
tests\test_authorization.py::test_invalid_token_rejected PASSED          [  7%]
tests\test_authorization.py::test_customer_role_forbidden_on_admin_endpoint PASSED [ 10%]
tests\test_authorization.py::test_admin_login_and_access_flow PASSED     [ 14%]
tests\test_categories.py::test_create_category_success PASSED            [ 17%]
tests\test_categories.py::test_create_category_hierarchy PASSED          [ 21%]
tests\test_categories.py::test_duplicate_category_slug_rejected PASSED   [ 25%]
tests\test_categories.py::test_prevent_self_parent_cycle PASSED          [ 28%]
tests\test_categories.py::test_prevent_indirect_cycle PASSED             [ 32%]
tests\test_categories.py::test_delete_category_with_products_restricted PASSED [ 35%]
tests\test_data_integrity.py::test_db_enforces_category_slug_uniqueness PASSED [ 39%]
tests\test_data_integrity.py::test_db_enforces_product_slug_uniqueness PASSED [ 42%]
tests\test_data_integrity.py::test_db_enforces_sku_code_uniqueness PASSED [ 46%]
tests\test_data_integrity.py::test_db_enforces_negative_stock_check_constraint PASSED [ 50%]
tests\test_data_integrity.py::test_db_enforces_negative_price_check_constraint PASSED [ 53%]
tests\test_data_integrity.py::test_db_enforces_foreign_key_category_restrict PASSED [ 57%]
tests\test_products.py::test_create_product_success PASSED               [ 60%]
tests\test_products.py::test_duplicate_product_slug_rejected PASSED      [ 64%]
tests\test_products.py::test_product_with_invalid_category_rejected PASSED [ 67%]
tests\test_products.py::test_publish_product_without_sellable_sku_rejected PASSED [ 71%]
tests\test_products.py::test_publish_product_with_valid_sku_succeeds PASSED [ 75%]
tests\test_skus.py::test_add_valid_sku_success PASSED                    [ 78%]
tests\test_skus.py::test_duplicate_sku_code_rejected PASSED              [ 82%]
tests\test_skus.py::test_invalid_variant_attribute_rejected PASSED       [ 85%]
tests\test_skus.py::test_invalid_variant_option_rejected PASSED          [ 89%]
tests\test_skus.py::test_negative_price_rejected PASSED                  [ 92%]
tests\test_skus.py::test_negative_stock_rejected PASSED                  [ 96%]
tests\test_skus.py::test_update_sku_patch PASSED                         [100%]

====================== 28 passed in 0.59s =======================
```

---

## 8. Known Limitations & Sprint 3 Backlog Hand-Off

### 8.1 Known Limitations of Sprint 2 Foundation
1. **Single-Node In-Memory Cache:** Redis caching is not yet active for category tree reads; queries currently resolve against SQL indexed tables.
2. **Synchronous Asset Referencing:** Media records in the `ASSETS` table currently persist external CDN/URL strings; direct multipart binary uploads and S3 presigned URL generation are reserved for Sprint 3.
3. **Admin Token Distribution:** Administrative authentication uses pre-configured secure server credentials rather than public self-registration (which is intentionally reserved for regular shoppers).

### 8.2 Sprint 3 Backlog Hand-Off
Sprint 3 builds directly on the catalog tables and SKU identities created in Sprint 2 without duplicating product or pricing logic:
* **Dynamic Specifications Engine:** Expanding JSON schema validation for footwear technical specifications (e.g. drop mm, heel stack, carbon plate stiffness).
* **Public Storefront Reads:** High-speed paginated endpoints (`GET /api/v1/products`) with multi-faceted filtering by brand, shoe size, terrain, and price range.
* **Catalog-to-Cart Readiness:** Connecting validated `skus.id` instances to `cart_items` with transactional row-level stock locking.
* **Asset Upload Pipeline:** S3 / Cloudinary presigned upload URLs with automated thumbnail generation.
