# 🏨 Hotel Management System — Backend Documentation

## Table of Contents
1. [Project Structure](#project-structure)
2. [Quick Start (Local)](#quick-start-local)
3. [API Reference](#api-reference)
4. [Frontend Integration Snippets](#frontend-integration-snippets)
5. [Deployment Guide (Railway)](#deployment-guide-railway)

---

## Project Structure

```
hotel-backend/
├── app/
│   ├── __init__.py          ← Flask app factory + DB init
│   ├── models.py            ← All database models
│   └── routes/
│       ├── auth.py          ← POST /api/auth/login, /register, /me
│       ├── rooms.py         ← CRUD /api/rooms/
│       ├── guests.py        ← CRUD /api/guests/
│       ├── bookings.py      ← CRUD /api/bookings/ + check-in/out
│       ├── staff.py         ← CRUD /api/staff/
│       ├── payments.py      ← CRUD /api/payments/
│       └── dashboard.py     ← GET /api/dashboard/
├── scripts/
│   └── seed.py              ← Creates admin + demo data
├── .env.example             ← Copy to .env
├── Procfile                 ← Railway/Heroku start command
├── railway.json             ← Railway config
├── requirements.txt
└── run.py                   ← Entry point
```

---

## Quick Start (Local)

```bash
# 1. Clone / download the project
cd hotel-backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your .env file
cp .env.example .env
# Edit .env and set a strong JWT_SECRET_KEY

# 5. Seed the database (creates admin + demo rooms)
python scripts/seed.py

# 6. Start the server
python run.py
# Server runs at http://localhost:5000
```

**Default admin login:** `admin@hotel.com` / `admin123`

---

## API Reference

All protected endpoints require the header:
```
Authorization: Bearer <your_jwt_token>
```

---

### 🔐 Auth — `/api/auth`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/login` | ❌ | Login, returns JWT token |
| POST | `/api/auth/register` | ❌ | Register new staff |
| GET | `/api/auth/me` | ✅ | Get current user info |

**POST /api/auth/login**
```json
// Request
{ "email": "admin@hotel.com", "password": "admin123" }

// Response 200
{
  "access_token": "eyJ...",
  "staff": { "id": 1, "name": "Admin", "role": "admin", ... }
}
```

---

### 🛏️ Rooms — `/api/rooms`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/rooms/` | List all rooms (filter: `?status=available`) |
| GET | `/api/rooms/<id>` | Get single room |
| POST | `/api/rooms/` | Create room |
| PUT | `/api/rooms/<id>` | Update room |
| DELETE | `/api/rooms/<id>` | Delete room |

**POST /api/rooms/** — Create room
```json
// Request
{
  "number": "305",
  "type": "suite",              // single | double | suite
  "floor": 3,
  "price_per_night": 200.0,
  "amenities": "WiFi, Jacuzzi",
  "status": "available"         // available | occupied | maintenance
}
```

---

### 👤 Guests — `/api/guests`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/guests/` | List all guests (filter: `?search=John`) |
| GET | `/api/guests/<id>` | Get single guest |
| POST | `/api/guests/` | Create guest |
| PUT | `/api/guests/<id>` | Update guest |
| DELETE | `/api/guests/<id>` | Delete guest |

**POST /api/guests/** — Create guest
```json
{
  "full_name": "Jane Smith",
  "email": "jane@example.com",
  "phone": "+234-801-000-0000",
  "id_type": "passport",         // passport | national_id | drivers_license
  "id_number": "AB987654",
  "nationality": "Nigerian",
  "notes": "VIP guest"
}
```

---

### 📅 Bookings — `/api/bookings`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/bookings/` | List bookings (filter: `?status=confirmed`) |
| GET | `/api/bookings/<id>` | Get single booking |
| POST | `/api/bookings/` | Create booking |
| PUT | `/api/bookings/<id>` | Update booking |
| DELETE | `/api/bookings/<id>` | Cancel booking |
| POST | `/api/bookings/<id>/checkin` | Check guest in |
| POST | `/api/bookings/<id>/checkout` | Check guest out |

**POST /api/bookings/** — Create booking
```json
{
  "guest_id": 1,
  "room_id": 2,
  "check_in": "2026-05-01",
  "check_out": "2026-05-05",
  "special_requests": "High floor preferred"
}
// total_amount is auto-calculated from room price × nights
```

**Booking Status Flow:**
```
confirmed → [POST /checkin] → checked_in → [POST /checkout] → checked_out
confirmed → [DELETE]        → cancelled
```

---

### 💰 Payments — `/api/payments`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/payments/` | List payments (filter: `?status=pending`) |
| GET | `/api/payments/<id>` | Get single payment |
| POST | `/api/payments/` | Record payment |
| PUT | `/api/payments/<id>` | Update payment |
| DELETE | `/api/payments/<id>` | Delete record |

**POST /api/payments/** — Record payment
```json
{
  "booking_id": 3,
  "amount": 360.00,
  "method": "card",       // cash | card | transfer
  "status": "paid",       // pending | paid | refunded
  "notes": "Paid at check-in"
}
```

---

### 👨‍💼 Staff — `/api/staff`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/staff/` | List all staff |
| GET | `/api/staff/<id>` | Get staff member |
| POST | `/api/staff/` | Add staff member |
| PUT | `/api/staff/<id>` | Update staff |
| DELETE | `/api/staff/<id>` | Deactivate staff |

---

### 📊 Dashboard — `/api/dashboard`

**GET /api/dashboard/**
```json
// Response
{
  "rooms": {
    "total": 10,
    "occupied": 4,
    "available": 5,
    "maintenance": 1,
    "occupancy_rate": 40.0
  },
  "bookings": {
    "checkins_today": 2,
    "checkouts_today": 1,
    "total_active": 4
  },
  "revenue": {
    "total_collected": 1800.00,
    "pending": 360.00
  },
  "guests": { "total": 23 },
  "recent_bookings": [...]
}
```

---

## Frontend Integration Snippets

Copy these into your HTML/JS files.

### Setup (paste once at the top of your JS)

```javascript
const API_URL = "http://localhost:5000/api";  // Change to your deployed URL

function getToken() {
  return localStorage.getItem("hotel_token");
}

async function api(path, options = {}) {
  const res = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
    },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || "Request failed");
  }
  return res.json();
}
```

### Login

```javascript
async function login(email, password) {
  const data = await api("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  localStorage.setItem("hotel_token", data.access_token);
  localStorage.setItem("hotel_user", JSON.stringify(data.staff));
  return data.staff;
}

// Usage
login("admin@hotel.com", "admin123").then(user => {
  console.log("Logged in as", user.name);
});
```

### Dashboard

```javascript
async function loadDashboard() {
  const data = await api("/dashboard/");
  document.getElementById("occupancy").textContent = data.rooms.occupancy_rate + "%";
  document.getElementById("available").textContent = data.rooms.available;
  document.getElementById("revenue").textContent = "$" + data.revenue.total_collected;
  document.getElementById("checkins").textContent = data.bookings.checkins_today;
}
```

### Rooms

```javascript
// Get all available rooms
async function getAvailableRooms() {
  return api("/rooms/?status=available");
}

// Create a room
async function createRoom(roomData) {
  return api("/rooms/", {
    method: "POST",
    body: JSON.stringify(roomData),
  });
}

// Update room status
async function setRoomStatus(roomId, status) {
  return api(`/rooms/${roomId}`, {
    method: "PUT",
    body: JSON.stringify({ status }),
  });
}
```

### Guests

```javascript
// Search guests
async function searchGuests(query) {
  return api(`/guests/?search=${encodeURIComponent(query)}`);
}

// Add guest
async function addGuest(guestData) {
  return api("/guests/", {
    method: "POST",
    body: JSON.stringify(guestData),
  });
}
```

### Bookings

```javascript
// Create booking
async function createBooking(guestId, roomId, checkIn, checkOut, notes) {
  return api("/bookings/", {
    method: "POST",
    body: JSON.stringify({
      guest_id: guestId,
      room_id: roomId,
      check_in: checkIn,       // "YYYY-MM-DD"
      check_out: checkOut,     // "YYYY-MM-DD"
      special_requests: notes,
    }),
  });
}

// Check in
async function checkIn(bookingId) {
  return api(`/bookings/${bookingId}/checkin`, { method: "POST" });
}

// Check out
async function checkOut(bookingId) {
  return api(`/bookings/${bookingId}/checkout`, { method: "POST" });
}
```

### Payments

```javascript
// Record payment
async function recordPayment(bookingId, amount, method) {
  return api("/payments/", {
    method: "POST",
    body: JSON.stringify({
      booking_id: bookingId,
      amount: amount,
      method: method,   // "cash" | "card" | "transfer"
      status: "paid",
    }),
  });
}
```

---

## Deployment Guide (Railway)

Railway is the easiest free option for hosting a Python/Flask backend with PostgreSQL.

### Step 1 — Push to GitHub

```bash
cd hotel-backend
git init
git add .
git commit -m "initial commit"
# Create a repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/hotel-backend.git
git push -u origin main
```

### Step 2 — Deploy on Railway

1. Go to [railway.app](https://railway.app) → **New Project**
2. Choose **Deploy from GitHub repo** → select your repo
3. Railway auto-detects Python and uses the `Procfile`

### Step 3 — Add PostgreSQL

1. In your Railway project, click **+ New** → **Database** → **PostgreSQL**
2. Railway automatically sets `DATABASE_URL` in your app's environment

### Step 4 — Set Environment Variables

In Railway → your service → **Variables**, add:
```
JWT_SECRET_KEY = some-very-long-random-string-here
```

The `DATABASE_URL` is set automatically by the PostgreSQL plugin.

### Step 5 — Seed the Database

In Railway → your service → **Shell** (or locally with the production URL):
```bash
python scripts/seed.py
```

### Step 6 — Update Frontend

Replace `http://localhost:5000` with your Railway URL:
```javascript
const API_URL = "https://your-app.railway.app/api";
```

---

## Security Notes for Production

- Change `admin123` immediately after first login
- Generate a strong `JWT_SECRET_KEY`: `python -c "import secrets; print(secrets.token_hex(32))"`
- Set `debug=False` in `run.py` before deploying
- Restrict `CORS` origins in `app/__init__.py` to your frontend domain
