# 本段代码先帮助你理解Depends
import fastapi_cdn_host
from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Any

app = FastAPI()

fastapi_cdn_host.patch_docs(app)

class SuccessResponse(BaseModel):
    msg: str = "操作成功"
    code: int = 0

class FailedResponse(BaseModel):
    msg: str = "操作失败"
    code: int = 1

class DataResponse(SuccessResponse):
    data: Any

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户登录名")
    role: str = Field(..., description="用户角色（'admin'/'user'）")

class UserDataResponse(DataResponse):
    data: UserBase  # 覆盖父类的 data: Any，指定为 UserBase 类型

def depends_func(user: UserBase):
    return {
        "username": f"depend {user.username}",
        "role": f"depend {user.role}"
    }

@app.post("/user", response_model=UserDataResponse)
async def get_user(user: UserBase = Depends(depends_func)):
    return {
        "data": user,
        "msg": "success",
        "code": 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app="main:app", reload=True)