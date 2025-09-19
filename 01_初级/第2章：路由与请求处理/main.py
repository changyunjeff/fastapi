from fastapi import FastAPI

app = FastAPI()

books_db = [
    {"id": 1, "title": "Python编程", "author": "张三"},
    {"id": 2, "title": "FastAPI实战", "author": "李四"},
    {"id": 3, "title": "数据结构与算法", "author": "王五"}
]

@app.get("/books/{book_id}")
async def get_book(book_id: int):
    for book in books_db:
        if book["id"] == book_id:
            return book
    return {"error": f"图书ID {book_id} 不存在"}
