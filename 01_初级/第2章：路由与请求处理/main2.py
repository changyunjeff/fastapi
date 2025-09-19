from fastapi import FastAPI

app = FastAPI()

# 模拟更大的图书数据库
books_db = [
    {"id": 1, "title": "Python编程1", "author": "张三"},
    {"id": 2, "title": "FastAPI实战1", "author": "李四"},
    {"id": 3, "title": "数据结构与算法1", "author": "王五"},
    {"id": 4, "title": "机器学习入门1", "author": "赵六"},
    {"id": 5, "title": "深度学习进阶1", "author": "钱七"},
    {"id": 6, "title": "计算机网络1", "author": "孙八"},
    {"id": 7, "title": "操作系统原理1", "author": "周九"},
    {"id": 8, "title": "数据库系统1", "author": "吴十"}
]

# 带分页功能的图书列表接口
@app.get("/books")
async def get_books(page: int=1, page_size: int=3) -> dict:
    """
    获取图书列表，支持分页
    :param page: 页码，默认为1
    :param page_size: 每条页数，默认为3
    :return:
    """
    # 计算起始和结束索引
    start_index = (page - 1) * page_size
    end_index = start_index + page_size

    # 获取当前页的图书
    current_books = books_db[start_index:end_index]

    return {
        "page": page,
        "page_size": page_size,
        "total": len(books_db),
        "data": current_books
    }

@app.get("/search")
async def search_books(query: str, page: int=1, page_size: int=3) -> dict:
    """
    搜索图书
    :param query:搜索关键词（必须）
    :param page: 页码，默认为1
    :param page_size: 每条页数，默认为3
    :return:
    """
    results = []
    for book in books_db:
        if query in book["title"] or query in book["author"]:
            results.append(book)

    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    current_books = results[start_index:end_index]

    return {
        "page": page,
        "page_size": page_size,
        "total": len(results),
        "data": current_books
    }
