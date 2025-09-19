import multiprocessing

config = {
    # 核心应用配置（对应命令行的 APP 参数 + --host/--port）
    "app": "main:app",  # 必须和命令行的 "main:app" 一致
    "host": "0.0.0.0",  # 对应命令行 --host 0.0.0.0
    "port": 8000,  # 对应命令行 --port 8000

    # 开发模式：reload 相关（对应命令行 --reload/--reload-dir 等）
    "reload": True,  # 开启自动重载（开发必备）
    "reload_dirs": ["."],  # 监听当前目录下所有文件（可指定具体目录如 ["api"]）
    "reload_includes": ["*.py", "*.html"],  # 只监听 py 和 html 文件
    "reload_excludes": ["*.log", "*.txt"],  # 排除 log 和 txt 文件

    # 日志配置（对应命令行 --log-level/--access-log）
    "log_level": "info",  # 日志级别：info/debug/error
    "access_log": True,  # 开启访问日志（默认开启，--no-access-log 关闭）

    # 生产环境可选（当前开发阶段可注释）
    "workers": multiprocessing.cpu_count() * 2 + 1,
    # "ssl_keyfile": "./ssl/key.pem", # HTTPS 私钥（生产用）
}