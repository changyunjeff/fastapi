from fastapi import FastAPI
from datetime import datetime

# 创建FastAPI应用实例
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/current-time")
async def get_current_time():
    # 获取当前时间
    current_time = datetime.now()
    # 格式化时间为字符串
    formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S")
    return {
        "current_time": formatted_time,
        "message": "当前系统时间",
    }