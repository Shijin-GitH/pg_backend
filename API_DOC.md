# PG Management System API Documentation

Base URL (development): `http://127.0.0.1:8000/`

All JSON bodies use `Content-Type: application/json`.
Authentication (where required) uses:

```http
Authorization: Bearer <access_token>
```

---

## Auth (JWT)

### POST `/api/token/`

Obtain access and refresh tokens.

- **Auth**: None
- **Body**
  - `username` (string) – email used as username
  - `password` (string)
- **Response 200**
  - `access` (string, JWT)
  - `refresh` (string, JWT)

---

### POST `/api/token/refresh/`

Refresh access token.

- **Auth**: None
- **Body**
  - `refresh` (string)
- **Response 200**
  - `access` (string, JWT)

---

## Users

### POST `/api/users/signup/`

Register a new user.

- **Auth**: None
- **Body**
  - `name` (string)
  - `email` (string)
  - `password` (string)
  - `phone` (string)
  - `address` (string)
  - `id_proof_number` (string)
  - `role` (string, `"ADMIN"` or `"USER"`)
- **Response 201**
  - `message`: `"User registered successfully"`
- **Response 400**
  - Standard DRF validation errors

---

## Rooms

### GET `/api/rooms/available/`

List available rooms.

- **Auth**: None
- **Params**: None
- **Response 200** – array of rooms
  - `id` (int)
  - `room_number` (string)
  - `rent_amount` (string/decimal)
  - `deposit_amount` (string/decimal)
  - `is_available` (bool)
  - `images` (array)
    - `image_url` (string)

---

## Bookings

### POST `/api/bookings/create/`

Create a booking.

- **Auth**: JWT (`IsAuthenticated`)
- **Body**
  - `user` (int, user ID)
  - `room` (int, room ID)
  - `check_in_date` (string, `YYYY-MM-DD`)
  - `check_out_date` (string, `YYYY-MM-DD`, optional)
  - `booking_status` (string, optional – will be forced to `"ACTIVE"`)
- **Response 200** – full booking object
  - `id` (int)
  - `user` (int)
  - `room` (int)
  - `booking_date` (string, `YYYY-MM-DD`)
  - `check_in_date` (string)
  - `check_out_date` (string or null)
  - `booking_status` (string, e.g. `"ACTIVE"`)
- **Response 400**
  - Serializer validation errors

---

## Payments

### POST `/api/payments/pay-rent/`

Record a rent payment.

- **Auth**: JWT (`IsAuthenticated`)
- **Body**
  - `user` (int, user ID)
  - `booking` (int, booking ID)
  - `amount` (string/decimal)
  - `payment_month` (string, `YYYY-MM`)
  - `payment_status` (string, optional – will be overwritten)
  - `payment_date` (string, optional – will be overwritten)
- **Behavior**
  - Backend sets `payment_status = "PAID"`, `payment_date = today`.
- **Response 200** – full rent payment object
  - `id` (int)
  - `user` (int)
  - `booking` (int)
  - `amount` (string/decimal)
  - `payment_month` (string)
  - `payment_date` (string, `YYYY-MM-DD`)
  - `payment_status` (string, `"PAID"`)

---

### POST `/api/payments/resolve-deposit/<deposit_id>/`

Resolve a deposit.

- **Auth**: JWT (`IsAuthenticated`)
- **URL Params**
  - `deposit_id` (int)
- **Body**: none
- **Behavior**
  - Sets deposit `status = "RESOLVED"`, `resolved_date = today`.
- **Response 200**
  - `{ "message": "Deposit resolved successfully" }`

---

## Complaints

### POST `/api/complaints/create/`

Create a complaint.

- **Auth**: JWT (`IsAuthenticated`)
- **Body**
  - `user` (int, user ID)
  - `subject` (string)
  - `description` (string)
  - `status` (string, optional – will be forced to `"PENDING"`)
- **Response 200** – full complaint object
  - `id` (int)
  - `user` (int)
  - `subject` (string)
  - `description` (string)
  - `status` (string, `"PENDING"`)
  - `created_at` (datetime string)
  - `resolved_at` (datetime string or null)

---

### POST `/api/complaints/resolve/<complaint_id>/`

Resolve a complaint.

- **Auth**: JWT (`IsAuthenticated`)
- **URL Params**
  - `complaint_id` (int)
- **Body**: none
- **Behavior**
  - Sets complaint `status = "RESOLVED"`, `resolved_at = now()`.
- **Response 200**
  - `{ "message": "Complaint resolved" }`

---

## Tenant Panel (role = USER)

All endpoints below require JWT and `role == "USER"` (permission `IsTenantUser`).

### GET `/api/tenant/dashboard/`

Tenant dashboard summary.

- **Auth**: JWT, role USER
- **Response 200**
  - If no active booking:
    - `{ "message": "No active booking" }`
  - Else:
    - `room` (string, room number)
    - `rentAmount` (decimal)
    - `rentStatus` (string, `"PAID"` or `"DUE"`)
    - `depositAmount` (decimal)
    - `depositStatus` (string or null, e.g. `"HELD"`, `"RESOLVED"`)

---

### GET `/api/tenant/payments/`

Tenant rent payment history.

- **Auth**: JWT, role USER
- **Response 200** – array of payments
  - `month` (string, `YYYY-MM`)
  - `amount` (decimal)
  - `status` (string, `"PAID"` or `"DUE"`)
  - `date` (string, `YYYY-MM-DD`)

---

### GET `/api/tenant/complaints/`

List tenant complaints.

- **Auth**: JWT, role USER
- **Response 200** – array of complaints
  - `id` (int)
  - `subject` (string)
  - `status` (string, `"PENDING"` or `"RESOLVED"`)
  - `createdAt` (datetime string)

---

### GET `/api/tenant/booking/`

Tenant booking details.

- **Auth**: JWT, role USER
- **Response 200**
  - If no booking:
    - `{ "message": "No booking found" }`
  - Else:
    - `room` (string, room number)
    - `roomType` (string, from `room.room_type` – ensure backend model provides this)
    - `checkIn` (string, `YYYY-MM-DD`)
    - `checkOut` (string or null, `YYYY-MM-DD`)
    - `status` (string, `"ACTIVE"`, `"COMPLETED"`, or `"CANCELLED"`)
    - `deposit` (decimal, `room.deposit_amount`)

---

## Admin Panel (role = ADMIN)

All endpoints below require JWT and `role == "ADMIN"` (permission `IsAdminUserRole`).

### GET `/api/admin/dashboard/`

Admin dashboard stats.

- **Auth**: JWT, role ADMIN
- **Response 200**
  - `totalTenants` (int)
  - `paidTenants` (int)
  - `unpaidTenants` (int)
  - `complaints` (int, pending complaints count)

---

### GET `/api/admin/tenants/`

List tenants with booking and deposit info.

- **Auth**: JWT, role ADMIN
- **Response 200** – array
  - `id` (int, tenant user ID)
  - `name` (string, first name)
  - `email` (string)
  - `phone` (string)
  - `bookingStatus` (string, `"ACTIVE"`, `"COMPLETED"`, `"CANCELLED"`, or `"NONE"`)
  - `room` (string or null, room number)
  - `depositAmount` (decimal)
  - `depositStatus` (string or null, `"HELD"`, `"RESOLVED"`)

---

### GET `/api/admin/payments/`

Paid vs unpaid tenants for current month.

- **Auth**: JWT, role ADMIN
- **Response 200**
  - `paid` (array)
    - `tenant` (string, first name)
    - `amount` (decimal)
    - `room` (string, room number)
  - `unpaid` (array)
    - `tenant` (string, first name)
    - `room` (string, room number)
    - `rent` (decimal, monthly rent amount)

---

### POST `/api/admin/checkout/<booking_id>/`

Checkout tenant, free room, resolve deposit.

- **Auth**: JWT, role ADMIN
- **URL Params**
  - `booking_id` (int)
- **Body**: none
- **Behavior**
  - Sets booking `booking_status = "COMPLETED"`, `check_out_date = today`.
  - Sets associated room `is_available = true`.
  - If a deposit exists for the booking, sets `status = "RESOLVED"`, `resolved_date = today`.
- **Response 200**
  - `{ "message": "Tenant checked out and deposit resolved successfully" }`

---

### POST `/api/admin/add-tenant/`

Create or attach a tenant with booking and deposit.

- **Auth**: JWT, role ADMIN
- **Body**
  - `name` (string)
  - `email` (string)
  - `phone` (string)
  - `room_id` (int or string) – can be either the room's database ID (from `/api/rooms/available/` `id` field) **or** the `room_number` value (e.g. `101`, `104`)
  - `check_in_date` (string, `YYYY-MM-DD`)
  - `deposit_amount` (string/decimal)
- **Behavior**
  - If no user with `email` exists, creates a new user:
    - `username = email`, `password = "temporary123"`, `role = "USER"`, sets `phone` and `first_name`.
  - If user already has an active booking, returns `400` with error.
  - Resolves room using `room_id` as either primary key ID or `room_number`; if not found, returns `404` error.
  - Creates active booking for user and room with given `check_in_date`.
  - Marks room unavailable (`is_available = false`).
  - Creates a `Deposit` with given `deposit_amount`, `status = "HELD"`, `payment_date = today`.
- **Response 200**
  - `message`: `"Tenant added successfully"`
  - `tenantId` (int, user ID)
  - `bookingId` (int, booking ID)
- **Response 400**
  - `{ "error": "Tenant already has an active booking" }` or
  - `{ "error": "Room is not available" }`

---

## General Notes

- Always include `Authorization: Bearer <access_token>` for any endpoint marked as JWT protected.
- Role restrictions:
  - Tenant panel endpoints require `role = "USER"`.
  - Admin panel endpoints require `role = "ADMIN"`.
- Error formats:
  - Validation errors: standard DRF serializer error shape per field.
  - Custom logic errors: typically `{ "error": "..." }` or `{ "message": "..." }`.
