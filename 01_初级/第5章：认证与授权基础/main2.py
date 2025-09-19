import fastapi_cdn_host
from fastapi import FastAPI, Depends, HTTPException, status
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
import uuid

app = FastAPI(title="JWT认证示例")
fastapi_cdn_host.patch_docs(app)

# ------------------------------
# 配置
# ------------------------------

# 密钥：实际应用中使用环境变量，且定期更换
SECRET_KEY = "sk-Cu86Aanw-9H76Bc-CchIPH"
# 算法
ALGORITHM = "HS256"
# 令牌过期时间(30分钟)
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ------------------------------
# 密码哈希
# ------------------------------

# 创建密码上下文，用于哈希和验证密码
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    """验证密码是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """生成密码的哈希值"""
    return pwd_context.hash(password)

# ------------------------------
# 模拟数据库
# ------------------------------

class User(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    disabled: Optional[bool] = None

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
        "hashed_password": get_password_hash("password123")
    },
    "janesmith": {
        "id": str(uuid.uuid4()),
        "username": "janesmith",
        "email": "janesmith@example.com",
        "full_name": "Jane Smith",
        "disabled": False,
        "hashed_password": get_password_hash("password123")
    }
}

def get_user(db, username: str):
    """从数据库获取用户"""
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None

def authenticate_user(fake_db, username: str, password: str):
    """验证用户凭据"""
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
    """创建访问令牌"""
    to_encode = data.copy()
    # 设置过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    # 生成JWT令牌
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# ------------------------------
# 认证依赖项
# ------------------------------

# 定义OAuth2密码模式的令牌URL
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前认证的用户"""
    # 定义认证失败的错误
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"Authenticate": "Bearer"},
    )
    try:
        # 解码JWT令牌
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # 获取用户名
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # 获取用户信息
    user = get_user(fake_users_db, username=username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    """获取当前活跃的用户"""
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="用户已禁用")
    return current_user

# ------------------------------
# 路由
# ------------------------------

# 登录接口：获取令牌
@app.post("/token", tags=["认证"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    用户登录并获取访问令牌
    
    使用OAuth2密码模式，需要提供：
    - username: 用户名
    - password: 密码
    """
    # 验证用户
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码不正确",
            headers={"Authenticate": "Bearer"},
        )
    
    # 设置令牌过期时间
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # 创建令牌
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # 返回令牌（符合OAuth2规范）
    return {"access_token": access_token, "token_type": "bearer"}

# 获取当前用户信息
@app.get("/users/me/", response_model=User, tags=["用户"])
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """获取当前登录用户的信息（需要认证）"""
    return current_user

# 获取当前用户的物品
@app.get("/users/me/items/", tags=["用户"])
async def read_own_items(current_user: User = Depends(get_current_active_user)):
    """获取当前登录用户的物品（需要认证）"""
    return [{"item_id": "1", "owner": current_user.username}]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app="main2:app", port=8000, reload=True)
