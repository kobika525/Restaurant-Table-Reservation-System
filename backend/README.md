# Restaurant Table Reservation System — Backend

**Team 2 | Hackathon Full-Stack Project**  
**Stack:** FastAPI · MySQL · SQLAlchemy · JWT

---

## Project Structure

```
restaurant_backend/
├── main.py                     # FastAPI app entry point
├── seed.py                     # Database seeder (admin + sample data)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
└── app/
    ├── database.py             # DB engine, session, Base
    ├── models.py               # SQLAlchemy ORM models
    ├── schemas.py              # Pydantic request/response schemas
    ├── core/
    │   └── security.py         # JWT, password hashing, auth dependencies
    └── routers/
        ├── auth.py             # POST /auth/register, /auth/login, /auth/profile
        ├── menu.py             # GET/POST/PUT/DELETE /menu
        ├── tables.py           # GET/POST/PUT/DELETE /tables
        ├── reservations.py     # GET/POST/PUT/DELETE /reservations
        └── admin.py            # GET /admin/dashboard, /admin/users
```

---

## Setup Instructions

### 1. Clone / copy the project
```bash
cd restaurant_backend
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# Edit .env and set your MySQL credentials and a strong SECRET_KEY
```

**.env values:**
| Variable | Description |
|---|---|
| `DATABASE_URL` | MySQL connection string |
| `SECRET_KEY` | Secret key for JWT signing |
| `ALGORITHM` | JWT algorithm (default: HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry in minutes |

### 5. Create the MySQL database
```sql
CREATE DATABASE restaurant_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Run the seeder (creates tables + admin account + sample data)
```bash
python seed.py
```

Default admin credentials:
- **Email:** admin@restaurant.com  
- **Password:** admin123

### 7. Start the server
```bash
uvicorn main:app --reload
```

API is now running at: **http://localhost:8000**  
Interactive docs: **http://localhost:8000/docs**

---

## API Endpoints

### Authentication
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/auth/register` | Public | Register new customer |
| POST | `/auth/login` | Public | Login, returns JWT token |
| GET | `/auth/profile` | Customer | Get own profile |
| PUT | `/auth/profile` | Customer | Update own profile |
| POST | `/auth/logout` | Customer | Logout (client discards token) |

### Menu
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/menu/` | Public | Browse available menu items (search & filter) |
| GET | `/menu/all` | Admin | All menu items including unavailable |
| GET | `/menu/{id}` | Public | Get single menu item |
| POST | `/menu/` | Admin | Add new menu item |
| PUT | `/menu/{id}` | Admin | Update menu item |
| DELETE | `/menu/{id}` | Admin | Delete menu item |
| GET | `/menu/categories/list` | Public | Get all categories |

### Tables
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/tables/` | Public | View available tables (filter by capacity/location) |
| GET | `/tables/all` | Admin | All tables including unavailable |
| GET | `/tables/{id}` | Public | Get single table |
| POST | `/tables/` | Admin | Add new table |
| PUT | `/tables/{id}` | Admin | Update table / toggle availability |
| DELETE | `/tables/{id}` | Admin | Delete table |

### Reservations
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/reservations/` | Customer | Make a reservation |
| GET | `/reservations/my` | Customer | View own reservation history |
| GET | `/reservations/{id}` | Customer/Admin | Get single reservation |
| DELETE | `/reservations/{id}` | Customer | Cancel pending reservation |
| GET | `/reservations/` | Admin | View all reservations |
| PUT | `/reservations/{id}/status` | Admin | Approve / reject / update status |
| PUT | `/reservations/{id}` | Admin | Update reservation details |

### Admin
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/admin/dashboard` | Admin | Get dashboard statistics |
| GET | `/admin/users` | Admin | List all users |
| GET | `/admin/users/{id}` | Admin | Get single user |
| DELETE | `/admin/users/{id}` | Admin | Delete user |

---

## Data Models

### User
| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| full_name | String | Customer's full name |
| email | String | Unique email address |
| password | String | Bcrypt hashed password |
| role | Enum | `customer` or `admin` |
| created_at | DateTime | Registration timestamp |

### Table
| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| table_number | String | Unique table identifier (e.g. T01) |
| capacity | Integer | Maximum number of guests |
| location | String | Indoor / Outdoor / Rooftop / Private Room |
| status | Enum | `available` or `unavailable` |

### Menu
| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| name | String | Item name |
| description | Text | Item description |
| category | String | Starter / Main / Dessert / Drink |
| price | Decimal | Item price |
| image | String | Image URL |
| is_available | Boolean | Whether item is on the menu |

### Reservation
| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| user_id | FK → User | Customer who made the booking |
| table_id | FK → Table | Reserved table |
| reservation_date | String | Date in YYYY-MM-DD format |
| reservation_time | String | Time in HH:MM format |
| guests | Integer | Number of guests |
| status | Enum | pending / approved / rejected / cancelled / completed |
| admin_note | Text | Admin note on status change |
| created_at | DateTime | Booking timestamp |

---

## Business Rules Implemented

- Email addresses must be unique (enforced at DB + API level)
- Passwords are bcrypt hashed — never stored in plain text
- Customers can only cancel **pending** reservations
- Only admins can approve or reject reservations
- Double booking prevention — no two approved/pending reservations for the same table, date, and time
- Guest count validated against table capacity
- Role-based access control on all protected routes

---

## Reservation Status Flow

```
Customer Books
      ↓
   PENDING
      ↓
Admin Reviews
  ↙       ↘
APPROVED  REJECTED
      ↓
  COMPLETED  ←  (Admin marks after dining)

Customer can cancel PENDING → CANCELLED
```
