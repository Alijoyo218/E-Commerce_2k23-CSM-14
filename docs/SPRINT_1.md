# Sprint 1: System Architecture & Scope Definition — StrideVault (Footwear E-Commerce)

**Course:** E-Commerce  
**Submission Platform:** GitHub Repository (`/docs/SPRINT_1.md`)  
**Format:** Markdown Document with Architectural Diagrams  

---

## 1. Introduction

Sprint 1 initiates the architectural planning and domain modeling phase of the **StrideVault** E-Commerce Software Development Life Cycle (SDLC) project. Prior to software implementation, system engineers and architects must formally define the target demographic, functional scope, underlying data structures, and technological frameworks.

The objective of this sprint is to establish the baseline system architecture and define the operational boundaries of an online footwear retail platform.

---

## 2. Project Deliverables

This structured Markdown document fulfills the four required architectural deliverables:

* **Target Audience & Market Focus:** User persona, core problem statement, and domain scope for the footwear industry.
* **MVP Feature Scope Matrix:** Prioritized functional specification of core user workflows (including size/variant selection).
* **Tech Stack Selection & Justification:** Technical rationale for selected software frameworks and infrastructure.
* **Entity-Relationship Diagram (ERD):** Relational database schema design handling footwear SKUs, sizes, inventory, and orders.

---

## 3. Specification Requirements

### Section 1: Target Audience & Market Focus

* **Primary Persona:** Retail footwear consumers aged 18–40 (sneaker enthusiasts, runners, and everyday casual buyers) who shop online via desktop and mobile browsers and value fast filtering by shoe size, brand, and style.
* **Core Pain Point:** Online shoe shoppers frequently experience frustration with fragmented size availability, unclear fit specifications, and slow checkout processes that result in high-demand sizes selling out mid-transaction.
* **Domain Scope:** Footwear & Apparel Retail (Athletic sneakers, casual lifestyle shoes, formal footwear, and running gear).

---

### Section 2: Minimum Viable Product (MVP) Feature Scope

The following six primary user workflows define the Minimum Viable Product (MVP), scoped for completion within a single academic semester:

| Category | Feature Name | Description | Priority |
| :--- | :--- | :--- | :--- |
| **Authentication** | User Registration & Authentication | Secure user signup/login using bcrypt password hashing and stateless JWT-based session management. | High (MVP) |
| **Catalog** | Footwear Catalog & Multi-Faceted Search | Browsing interface supporting filtering by category (Running, Casual, Formal), brand, price range, and US/UK shoe size. | High (MVP) |
| **Product Detail** | Size & Variant Selection | Interactive product view displaying real-time stock levels per shoe size and colorway before cart addition. | High (MVP) |
| **Cart** | Persistent Cart Management | State-persistent shopping cart allowing authenticated and guest users to add, update quantities, or remove specific shoe sizes. | High (MVP) |
| **Checkout** | Order Processing & Payment | Stripe test-mode payment gateway integration, shipping address capture, atomic stock deduction, and order instantiation. | High (MVP) |
| **Admin** | Inventory & SKU Control | Administrative CRUD dashboard for managing shoe listings, uploading product imagery, and updating size-specific stock counts. | Medium |

---

### Section 3: Tech Stack Selection & Justification

* **Frontend Framework:** **Next.js (React + TypeScript + Tailwind CSS)**
  * **Justification:** Next.js provides hybrid Server-Side Rendering (SSR) and Static Site Generation (SSG), which drastically improves initial page load speeds and Search Engine Optimization (SEO) for public shoe catalog pages compared to a pure client-side Single Page Application (SPA) like standard Vite/React. TypeScript ensures type safety across complex product variant objects (sizes, colors, prices).

* **Backend Infrastructure:** **FastAPI / Python (and Node.js)**
  * **Justification:** FastAPI provides asynchronous high-performance request handling, automatic OpenAPI/Swagger interactive documentation, and native schema validation with Pydantic v2. This ensures type safety for footwear variant matrices (e.g., shoe sizes, widths, and colorways) and eliminates serialization errors.

* **Database Management System:** **PostgreSQL (Production) & SQLite (Local Development/Testing)**
  * **Justification:** Footwear e-commerce requires strict ACID compliance to prevent race conditions and overselling when multiple users purchase the last pair of a specific shoe size simultaneously. Relational SQL enforces foreign key integrity, column-level CHECK constraints (preventing negative inventory or negative prices), and unique SKU code constraints.

* **Caching & Asynchronous Processing (Optional):** **Redis**
  * **Justification:** Redis provides sub-millisecond in-memory caching for frequently queried catalog filters (e.g., trending sneakers) and temporary shopping cart state, offloading repetitive read queries from the database during high-traffic product drops.

---

### Section 4: Entity-Relationship Diagram (ERD)

The relational database schema below models the footwear domain. To accurately track inventory by shoe size and color, `PRODUCT_VARIANTS` is introduced alongside the core required entities (`USERS`, `CATEGORIES`, `PRODUCTS`, `CART`, `CART_ITEMS`, `ORDERS`, `ORDER_ITEMS`).

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    USERS ||--|| CART : owns
    CATEGORIES ||--o{ PRODUCTS : categorizes
    PRODUCTS ||--|{ PRODUCT_VARIANTS : has_sizes
    CART ||--o{ CART_ITEMS : contains
    PRODUCT_VARIANTS ||--o{ CART_ITEMS : added_to
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCT_VARIANTS ||--o{ ORDER_ITEMS : ordered_in

    USERS {
        int id PK
        varchar full_name
        varchar email
        varchar password_hash
        varchar role
        timestamp created_at
    }

    CATEGORIES {
        int id PK
        varchar name
        varchar slug
        varchar description
    }

    PRODUCTS {
        int id PK
        int category_id FK
        varchar brand
        varchar name
        text description
        decimal base_price
        varchar image_url
        timestamp created_at
    }

    PRODUCT_VARIANTS {
        int id PK
        int product_id FK
        varchar sku
        decimal shoe_size
        varchar color
        int stock_quantity
    }

    CART {
        int id PK
        int user_id FK
        timestamp updated_at
    }

    CART_ITEMS {
        int id PK
        int cart_id FK
        int variant_id FK
        int quantity
    }

    ORDERS {
        int id PK
        int user_id FK
        decimal total_amount
        varchar status
        text shipping_address
        varchar payment_intent_id
        timestamp created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        int variant_id FK
        int quantity
        decimal unit_price
    }
```

#### Schema Highlights & Cardinality Rules
1. **Users to Orders (`1:N`):** One registered customer can place multiple historical orders.
2. **Users to Cart (`1:1`):** Each user maintains one active persistent shopping cart.
3. **Categories to Products (`1:N`):** Categories (e.g., *Running*, *Sneakers*, *Boots*) group multiple shoe models.
4. **Products to Product_Variants (`1:N`):** A base shoe model (e.g., *Air Runner Pro*) maps to multiple specific SKUs differentiated by `shoe_size` and `color` so stock is tracked accurately per size.
5. **Orders to Order_Items (`1:N`):** Each order contains one or more line items storing the frozen `unit_price` at the time of checkout.

---

## 4. Submission Guidelines

1. Initialize a dedicated GitHub repository for the project team.
2. Grant administrative/collaborator permissions to the course instructor and assigned teaching assistant.
3. Commit this `SPRINT_1.md` specification document to `/docs/SPRINT_1.md` on the primary branch.
4. Submit the repository URL to the Learning Management System (LMS) prior to the published deadline.

---

## 5. Evaluation Criteria Alignment

| Criterion | Weight | Implementation Coverage in This Document |
| :--- | :--- | :--- |
| **Architecture Clarity** | 30% | Justifies Next.js, Node/Express, PostgreSQL, and Redis specifically for footwear SEO, variant typing, and ACID stock locking. |
| **ERD Completeness & Validity** | 40% | Defines PKs, FKs, SQL data types, cardinalities, and normalizes shoe sizes/SKUs via `PRODUCT_VARIANTS`. |
| **Scope Feasibility** | 20% | Bounds MVP to 6 core workflows achievable within a single semester. |
| **Documentation Quality** | 10% | Structured cleanly in GitHub-flavored Markdown with native Mermaid.js diagram syntax. |
