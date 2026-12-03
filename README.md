# Data Science API

Local learning project with PostgreSQL-backed authentication. No trained model yet.

## Setup
Clone the repository, create a virtual environment with py -m venv .venv, and install requirements using .venv\Scripts\python.exe -m pip install -r requirements.txt (Windows PowerShell).
Create a local PostgreSQL database named datascience and a non-admin login ds_app with CONNECT on the database and USAGE, CREATE on its public schema. Set a password using psql's \password command.
Copy .env.example to .env if it does not exist. Fill in database settings and generate JWT_SECRET using .venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))". Never commit .env.
Start with .venv\Scripts\python.exe -m uvicorn app.main:app --reload. Open http://127.0.0.1:8000/docs.
POST /register with a username and password of at least 12 characters. Then use Authorize with those credentials and test GET /me. Previous environment-only users must register again.

## Authentication
app/database.py manages the SQLAlchemy engine and per-request sessions. app/models.py defines users with unique usernames and Argon2id password hashes. app/schemas.py validates registration. app/main.py registers users and checks login credentials. app/auth.py issues HS256 JWTs with a user ID subject, issuer, audience, issued-at and 15-minute expiration. Protected endpoints validate claims and look up the user by ID. Tokens are signed, not encrypted. No refresh or revocation is implemented. Sign in again after expiry.

## Limitations
Local demo only. Open registration, no rate limits, no roles, no migrations (tables created on startup), no automated tests or production deployment. Use HTTPS, managed secrets, restricted database permissions and an identity provider or hardened authentication before public deployment. POST /predict returns 501 until a model is integrated.
