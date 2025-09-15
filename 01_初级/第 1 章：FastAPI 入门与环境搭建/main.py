from fastapi import FastAPI

# 创建FastAPI应用实例
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}