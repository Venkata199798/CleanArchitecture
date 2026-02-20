from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from src.adapters.repositories.user_repository import UserRepository  # We'll create this next
from passlib.context import CryptContext
from src.frameworks.dependencies.database import get_db, engine, Base
from src.core.entities.user import User  
from fastapi.security import OAuth2PasswordRequestForm
from src.adapters.auth.jwt_handler import create_access_token, verify_password  # We'll add verify_password next
# ... existing imports ...

from src.frameworks.dependencies.current_user import get_current_user_from_state
from src.frameworks.middlewares.auth_middleware import AuthMiddleware

app = FastAPI(title="Clean FastAPI Project")

# Add middleware
app.add_middleware(AuthMiddleware)

# ... rest of your routes ...

app = FastAPI(title="My Clean FastAPI Project")
app.add_middleware(AuthMiddleware)


@app.get("/users/me")
def read_current_user(current_user: User = Depends(get_current_user_from_state)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email
    }
@app.get("/")
def read_root():
    return {"message": "Hello From Fast API."}

@app.get("/health")
def health_check():
    return {"status": "ok", "app": "fastapi-clean"}

@app.get("/db-test")
def test_db_connection(db: Session = Depends(get_db)):
    try:
        result = db.execute(text("SELECT 1 AS test")).fetchone()
        return {
            "status": "DB connection successful",
            "result": result._asdict() if result else None
        }
    except Exception as e:
        return {
            "status": "DB connection failed",
            "error": str(e)
        }
@app.get("/table-test")
def test_users_table(db: Session = Depends(get_db)):
    try:
        # Simple query to check if 'users' table exists and has the columns
        result = db.execute(text("SELECT TOP 1 id, username, email, hashed_password FROM users")).fetchone()
        return {
            "status": "Users table exists and is accessible",
            "result": result._asdict() if result else "Table exists but empty"
        }
    except Exception as e:
        return {
            "status": "Users table check failed",
            "error": str(e)
        }
    # Pydantic model for request body
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

# Password hasher (we'll use bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@app.post("/users/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    repo = UserRepository(db)
    
    # Check if username or email already exists
    if repo.get_by_username(user.username):
        return {"error": "Username already taken"}
    if repo.get_by_email(user.email):
        return {"error": "Email already registered"}
    
    # Hash password
    hashed_password = pwd_context.hash(user.password)
    
    # Create user entity
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    
    created = repo.add(new_user)
    
    return {
        "id": created.id,
        "username": created.username,
        "email": created.email,
        "message": "User registered successfully"
    }
@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    repo = UserRepository(db)
    user = repo.get_by_username(form_data.username)
    
    if not user or not pwd_context.verify(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": user.username}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
# Auto-create tables (development only)
Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)