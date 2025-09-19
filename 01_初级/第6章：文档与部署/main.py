import fastapi_cdn_host
from fastapi import FastAPI, APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional

# ------------------------------
# 1. 初始化FastAPI应用并配置文档信息
# ------------------------------

app = FastAPI(
    title="图书管理系统API",
    description="""
    这是一个图书管理系统的API接口文档。
    提供图书、作者和分类的管理功能，包括：
    - 图书的CRUD操作
    - 作者信息管理
    - 图书分类管理
    
    系统支持用户认证和权限控制，确保数据安全。
    """,
    version="1.0.0",
    contact={
        "name": "技术支持",
        "url": "https://example.com/support",
        "email": "support@example.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    # 文档URL路径配置（可选）
    docs_url="/api-docs",  # Swagger UI文档路径，默认为/docs
    redoc_url="/api-redoc",  # ReDoc文档路径，默认为/redoc
    # 如果需要禁用文档，可以设置为None
    # docs_url=None,
    # redoc_url=None,
)

fastapi_cdn_host.patch_docs(app)

# ------------------------------
# 2. 定义数据模型
# ------------------------------

class Author(BaseModel):
    id: int
    name: str
    bio: Optional[str] = None
    
    class Config:
        orm_mode = True

class BookBase(BaseModel):
    """图书基本信息模型"""
    title: str
    isbn: str
    description: Optional[str] = None
    author_id: int

class BookCreate(BookBase):
    """创建图书时使用的模型"""
    pass

class Book(BookBase):
    """返回图书信息时使用的模型，包含ID和作者信息"""
    id: int
    author: Author
    
    class Config:
        orm_mode = True

# ------------------------------
# 3. 使用APIRouter分组管理路由并添加文档描述
# ------------------------------

# 创建图书相关的路由分组
books_router = APIRouter(
    prefix="/books",
    tags=["图书管理"],  # 标签用于在文档中分组展示
    # 该分组所有路由的共同描述
    # description="提供图书的创建、查询、更新和删除功能"
)

# 创建作者相关的路由分组
authors_router = APIRouter(
    prefix="/authors",
    tags=["作者管理"],
    # description="提供作者信息的管理功能"
)

# ------------------------------
# 4. 定义路由并添加详细文档
# ------------------------------

@books_router.get("/", response_model=List[Book], summary="获取图书列表")
def get_books(
    skip: int = 0, 
    limit: int = 100,
    author_id: Optional[int] = None
):
    """
    获取图书列表，支持以下功能：
    
    - 分页查询：通过skip和limit参数控制
    - 按作者筛选：通过author_id参数指定作者ID
    - 结果包含图书所属作者的详细信息
    
    参数说明：
    - skip：跳过前面的记录数，默认为0
    - limit：最多返回的记录数，默认为100
    - author_id：可选，指定作者ID筛选图书
    """
    # 实际应用中这里会查询数据库
    return []

@books_router.get("/{book_id}", response_model=Book, summary="获取图书详情")
def get_book(book_id: int):
    """根据图书ID获取单本图书的详细信息，包括：
    
    - 图书基本信息（标题、ISBN、描述等）
    - 所属作者的详细信息
    
    如果图书不存在，将返回404错误。
    """
    # 实际应用中这里会查询数据库
    return {"id": book_id, "title": "示例图书", "isbn": "1234567890", "author_id": 1, "author": {"id": 1, "name": "示例作者"}}

@books_router.post("/", response_model=Book, status_code=201, summary="创建新图书")
def create_book(book: BookCreate):
    """创建新图书，需要提供：
    
    - 图书标题（必填）
    - ISBN编号（必填）
    - 图书描述（可选）
    - 作者ID（必填）
    
    系统会验证输入数据的有效性，包括：
    - ISBN格式是否正确
    - 作者ID是否存在
    """
    # 实际应用中这里会保存到数据库
    return {"id": 1, **book.dict(), "author": {"id": book.author_id, "name": "示例作者"}}

@authors_router.get("/", response_model=List[Author], summary="获取作者列表")
def get_authors(skip: int = 0, limit: int = 100):
    """获取所有作者的列表，支持分页查询"""
    # 实际应用中这里会查询数据库
    return []

# ------------------------------
# 5. 注册路由
# ------------------------------

app.include_router(books_router)
app.include_router(authors_router)

# 根路径路由
@app.get("/", include_in_schema=False)  # 不在文档中显示
def read_root():
    return {
        "message": "欢迎使用图书管理系统API",
        "docs": "/api-docs",
        "redoc": "/api-redoc"
    }

if __name__ == "__main__":
    import uvicorn
    from uvicorn_config import config
    uvicorn.run(**config)
