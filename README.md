# Data Science API

Starter project for a future ML prediction service. Authentication is implemented for one configured demo user; no trained model or database is included.

## Local setup (Windows PowerShell)

```powershell
git clone https://github.com/vinodkumar09me47-commits/datascience.git
cd datascience
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
.venv\Scripts\python.exe -c "from pwdlib import PasswordHash; from getpass import getpass; print(PasswordHash.recommended().hash(getpass('Password: ')))"
```

Copy the generated secret and password hash into the local .env file as JWT_SECRET and APP_PASSWORD_HASH. Never commit this file. Start the service:

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and use Authorize with the configured username and your original password. Test GET /me. POST /predict requires authentication but returns 501 until a model is integrated.

## Authentication flow

POST /token accepts form credentials. Argon2id verifies the password against the configured hash. Successful login returns a signed HS256 JWT with subject, issuer, audience, issued-at and 15-minute expiration. The client sends Authorization: Bearer TOKEN on protected requests. The current_user dependency validates signature, claims and configured user. Invalid credentials or tokens return 401. JWT contents are signed, not encrypted. Keep tokens in memory for this demo; do not log them. No refresh token or server-side revocation is implemented; sign in again after expiry.

## Production roadmap

Add PostgreSQL user storage, authorization roles, login rate limits, token revocation or an identity provider, HTTPS, managed secrets, automated tests, dependency locking, model training and evaluation, monitoring and AWS deployment. Do not expose the demo service publicly before hardening. Docker is provided for local packaging: build with docker build -t datascience . and run with docker run --env-file .env -p 127.0.0.1:8000:8000 datascience.
