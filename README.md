# MES Backend - Python Django

## Overview

The MES Backend is a robust backend system for the Manufacturing Execution System (MES), designed to handle production planning, tracking, and management efficiently.

---

## Tech Stack

- **Language**: Python 3.11.9
- **Framework**: Django 5.2.11
- **API Framework**: Django REST Framework (DRF)
- **Authentication**: JWT (Access & Refresh Tokens with rotation)
- **Password Hashing**: bcrypt
- **Database**: MySQL 8.4.8

---

## Database Configuration

The backend uses UTF-8 full Unicode support across the database and all tables.

### Character Set & Collation

- **Database-level**: `utf8mb4` with collation `utf8mb4_0900_ai_ci`
- **Table-level**: All tables inherit `utf8mb4_0900_ai_ci`
- **Column-level**: All string-based columns (varchar, char, text) use `utf8mb4_0900_ai_ci`

### Verification Commands

```sql
-- Check MySQL version
SELECT VERSION();

-- Verify database collation
SHOW CREATE DATABASE mes_database;

-- Verify table collation
SELECT TABLE_NAME, TABLE_COLLATION
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'mes_database';
```

---

## Authentication & Security

- **JWT-based Authentication**: Stateless access tokens with refresh tokens.
- **Refresh Token Management**:
  - Tokens hashed using SHA-256 before persisting.
  - Old tokens revoked during rotation.
  - Supports multiple devices via `device_id`.
- **Logout Handling**:
  - Refresh tokens invalidated on logout.
  - JWT blacklist table for forced invalidation.

---

## CORS Configuration

- **Development**:
  - All origins allowed.
  - Credentials supported.

---

## Project Setup

### Prerequisites

- Python 3.11.9
- MySQL 8.4.8
- Django 5.2.11

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd MES-backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure the database in `settings.py`.

### Running the Project

1. Apply migrations:
   ```bash
   python manage.py migrate
   ```
2. Seed initial data:
   ```bash
   python manage.py seed_initial_data
   ```
3. Start the development server:
   ```bash
   python manage.py runserver
   ```

---

## Seeding & Migrations

### Migrations

- To create migrations for new models:
  ```bash
  python manage.py makemigrations
  ```
- To apply migrations:
  ```bash
  python manage.py migrate
  ```

### Seeding Data

- Seed admin users:
  ```bash
  python manage.py seed_admin_users
  ```
- Seed initial data:
  ```bash
  python manage.py seed_initial_data
  ```
- Seed users:
  ```bash
  python manage.py seed_users
  ```

---

## Status

- Authentication foundation complete.
- Token lifecycle management implemented.
- Database schema stable.
- Ready for further feature development.

---

## Contribution

Contributions are welcome! Please follow the standard Git workflow:

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Submit a pull request.

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.
