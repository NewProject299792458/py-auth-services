# Auth & Users (FastAPI + Auth0/Cognito) — POC

POC showing JWT validation & role-based access using **Auth0** or **AWS Cognito** tokens.
Includes a local **password flow** for demo only.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Env (optional):
```
AUTH_DOMAIN=your-tenant.auth0.com
AUTH_AUDIENCE=api://default
JWKS_URL=https://your-tenant/.well-known/jwks.json
```

Endpoints:
- `POST /auth/token` (demo password flow) → returns demo JWT
- `GET /me` (requires Bearer) → returns claims
- `GET /admin` (role=admin) → RBAC demo
