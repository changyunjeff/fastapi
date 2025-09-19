from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import fastapi_cdn_host
import uuid

app = FastAPI(title="基于角色的权限控制示例")
fastapi_cdn_host.patch_docs(app)

# ------------------------------
# 配置
# ------------------------------

SECRET_KEY = "your-secret-key-keep-it-safe-and-secret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ------------------------------
# 密码哈希
# ------------------------------

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# ------------------------------
# 角色定义
# ------------------------------

class Role:
    """角色常量定义"""
    USER = "user"       # 普通用户
    ADMIN = "admin"     # 管理员

# ------------------------------
# 模拟数据库
# ------------------------------

class User(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    disabled: Optional[bool] = None
    role: str = Role.USER  # 默认角色为普通用户

class UserInDB(User):
    hashed_password: str

# 预存的用户（密码都是"password123"的哈希值）
fake_users_db = {
    "johndoe": {
        "id": str(uuid.uuid4()),
        "username": "johndoe",
        "email": "johndoe@example.com",
        "full_name": "John Doe",
        "disabled": False,
        "role": Role.USER,
        "hashed_password": get_password_hash("password123")
    },
    "admin": {
        "id": str(uuid.uuid4()),
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        "disabled": False,
        "role": Role.ADMIN,
        "hashed_password": get_password_hash("admin123")
    }
}

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(** user_dict)
    return None

def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

# ------------------------------
# JWT令牌操作
# ------------------------------

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# ------------------------------
# 认证和权限依赖项
# ------------------------------

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user(fake_users_db, username=username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="用户已禁用")
    return current_user

def get_current_admin_user(current_user: User = Depends(get_current_active_user)):
    """仅允许管理员访问的依赖项"""
    if current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有足够的权限执行此操作"
        )
    return current_user

# ------------------------------
# 模拟数据：用户消息
# ------------------------------

messages = [
    {"id": 1, "content": "这是一条公共消息", "is_public": True},
    {"id": 2, "content": "这是一条用户消息", "is_public": False, "user_id": fake_users_db["johndoe"]["id"]},
    {"id": 3, "content": "这是另一条用户消息", "is_public": False, "user_id": fake_users_db["admin"]["id"]},
    {"id": 4, "content": "这是一条管理员消息", "is_public": False, "user_id": None, "is_admin": True}
]

# ------------------------------
# 路由
# ------------------------------

# 登录接口
@app.post("/token", tags=["认证"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码不正确",
            headers={"Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # 在令牌中包含用户角色
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

# 公共接口（无需认证）
@app.get("/public/messages", tags=["消息"])
async def get_public_messages():
    """获取所有公共消息（无需认证）"""
    return [msg for msg in messages if msg["is_public"]]

# 普通用户接口（需要用户认证）
@app.get("/user/messages", tags=["消息"])
async def get_user_messages(current_user: User = Depends(get_current_active_user)):
    """获取当前用户可访问的消息（需要用户认证）"""
    # 用户可以查看公共消息和自己的消息
    return [
        msg for msg in messages 
        if msg["is_public"] or (not msg["is_public"] and msg["user_id"] == current_user.id)
    ]

# 管理员接口（需要管理员权限）
@app.get("/admin/messages", tags=["消息"])
async def get_all_messages(current_admin: User = Depends(get_current_admin_user)):
    """获取所有消息（仅管理员可访问）"""
    return messages

@app.get("/admin/users", tags=["用户管理"])
async def get_all_users(current_admin: User = Depends(get_current_admin_user)):
    """获取所有用户信息（仅管理员可访问）"""
    # 转换为User模型，不包含密码哈希
    return [User(**user_data) for user_data in fake_users_db.values()]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app="main3:app", port=8000, reload=True)
