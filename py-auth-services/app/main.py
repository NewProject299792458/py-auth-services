from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from pydantic import BaseModel
from datetime import datetime, timedelta
from passlib.context import CryptContext

SECRET = "demo-secret-not-for-prod"
ALGO = "HS256"

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/token")

fake_users = {
    "admin@demo.com": {"password": pwd.hash("admin"), "roles": ["admin", "user"]},
    "user@demo.com": {"password": pwd.hash("user"), "roles": ["user"]},
}

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class User(BaseModel):
    email: str
    roles: list[str]

app = FastAPI(title="Auth & Users POC")

def create_token(email: str, roles: list[str]) -> str:
    payload = {
        "sub": email,
        "roles": roles,
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)

def get_current_user(token: str = Depends(oauth2)) -> User:
    try:
        data = jwt.decode(token, SECRET, algorithms=[ALGO])
        return User(email=data["sub"], roles=data.get("roles", []))
    except JWTError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

@app.post("/auth/token", response_model=Token)
def token(form: OAuth2PasswordRequestForm = Depends()):
    user = fake_users.get(form.username)
    if not user or not pwd.verify(form.password, user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    return Token(access_token=create_token(form.username, user["roles"]))

@app.get("/me", response_model=User)
def me(u: User = Depends(get_current_user)):
    return u

@app.get("/admin")
def admin(u: User = Depends(get_current_user)):
    if "admin" not in u.roles:
        raise HTTPException(status_code=403, detail="Forbidden")
    return {"ok": True, "who": u.email}
