from fastapi import FastAPI, Depends, HTTPException, Request
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time
import fastapi_cdn_host

app = FastAPI(title="请求速率限制示例")
fastapi_cdn_host.patch_docs(app)

# ------------------------------
# 速率限制依赖项
# ------------------------------

class RateLimiter:
    """
    基于IP地址的请求速率限制器
    
    - 限制每个IP在指定时间窗口内的最大请求数
    """
    
    def __init__(self, max_requests: int, time_window: int):
        """
        初始化速率限制器
        
        - max_requests: 时间窗口内的最大请求数
        - time_window: 时间窗口（秒）
        """
        self.max_requests = max_requests
        self.time_window = time_window
        # 存储每个IP的请求时间戳
        self.requests: Dict[str, List[float]] = {}
    
    def __call__(self, request: Request):
        """检查请求是否超过速率限制"""
        # 获取客户端IP地址
        client_ip = request.client.host
        
        # 清理过期的请求记录
        now = time.time()
        if client_ip in self.requests:
            # 只保留时间窗口内的请求记录
            self.requests[client_ip] = [
                timestamp for timestamp in self.requests[client_ip]
                if now - timestamp < self.time_window
            ]
        
        # 初始化新IP的请求记录
        if client_ip not in self.requests:
            self.requests[client_ip] = []
        
        # 检查是否超过最大请求数
        if len(self.requests[client_ip]) >= self.max_requests:
            # 计算需要等待的时间
            oldest_request = self.requests[client_ip][0]
            wait_time = self.time_window - (now - oldest_request)
            raise HTTPException(
                status_code=429,  # 429 Too Many Requests
                detail=f"请求过于频繁，请在{wait_time:.1f}秒后重试",
                headers={"Retry-After": str(int(wait_time))}
            )
        
        # 记录当前请求时间
        self.requests[client_ip].append(now)
        return client_ip

# 创建不同的速率限制器实例
# 示例1：10秒内最多5次请求
strict_limiter = RateLimiter(max_requests=5, time_window=10)
# 示例2：60秒内最多30次请求
relaxed_limiter = RateLimiter(max_requests=30, time_window=60)

# ------------------------------
# 路由
# ------------------------------

@app.get("/", tags=["公开"])
def read_root():
    return {"message": "欢迎使用带速率限制的API"}

@app.get("/limited/strict", tags=["速率限制"])
def strict_limited_endpoint(client_ip: str = Depends(strict_limiter)):
    """严格限制的接口：10秒内最多5次请求"""
    return {
        "message": "这是一个严格限制的接口",
        "your_ip": client_ip,
        "limit": "10秒内最多5次请求"
    }

@app.get("/limited/relaxed", tags=["速率限制"])
def relaxed_limited_endpoint(client_ip: str = Depends(relaxed_limiter)):
    """宽松限制的接口：60秒内最多30次请求"""
    return {
        "message": "这是一个宽松限制的接口",
        "your_ip": client_ip,
        "limit": "60秒内最多30次请求"
    }

@app.get("/admin/statistics", tags=["管理员"])
def get_rate_limit_statistics():
    """获取速率限制统计信息（仅示例用）"""
    return {
        "strict_limiter": {
            "max_requests": strict_limiter.max_requests,
            "time_window": strict_limiter.time_window,
            "ip_count": len(strict_limiter.requests)
        },
        "relaxed_limiter": {
            "max_requests": relaxed_limiter.max_requests,
            "time_window": relaxed_limiter.time_window,
            "ip_count": len(relaxed_limiter.requests)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", port=8000, reload=True)
