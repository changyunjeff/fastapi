from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

class BookBase(BaseModel):
    title: str
    author: str
    description: Optional[str] = None

class BookCreate(BookBase):
    pass

class Book(BookBase):
    id: int

    class Config:
        orm_mode = True # 支持ORM模型转换

# 模拟数据库
books_db = [
    {"id": 1, "title": "Python编程", "author": "张三", "description": "入门级Python教程"},
    {"id": 2, "title": "FastAPI实战", "author": "李四", "description": "FastAPI开发指南"}
]

def get_next_id():
    return max(book["id"] for book in books_db) + 1 if books_db else 1

# 1. 获取所有图书
@app.get("/books", response_model=List[Book])
async def get_all_books(page: int = 1, page_size: int = 100):
    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    if end_index > len(books_db):
        end_index = len(books_db)
    return books_db[start_index:end_index]

# 2. 获取单本图书
@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    book = next(book for book in books_db if book["id"] == book_id)
    if book is None:
        raise HTTPException(status_code=404)
    return book

# 3. 创建新图书
@app.post("/books", response_model=Book, status_code=201)
async def create_book(book: BookCreate):
    new_book = {
        "id": get_next_id(),
        "title": book.title,
        "author": book.author,
        "description": book.description,
    }
    books_db.append(new_book)
    return new_book

# 4. 更新图书
@app.put("/books/{book_id}", response_model=Book)
async def update_book(book_id: int, book: BookCreate):
    for index, existing_book in enumerate(books_db):
        if existing_book["id"] == book_id:
            updated_book = {
                "id": existing_book["id"],
                "title": book.title,
                "author": book.author,
                "description": book.description,
            }
            books_db[index] = updated_book
            return updated_book
    raise HTTPException(status_code=404)

# 5. 删除图书
@app.delete("/books/{book_id}", status_code=204)
async def delete_book(book_id: int):
    global books_db
    for index, existing_book in enumerate(books_db):
        if existing_book["id"] == book_id:
            del books_db[index]
            return None

    raise HTTPException(status_code=404)
