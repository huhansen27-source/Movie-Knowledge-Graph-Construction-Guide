from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from neo4j_conn import MovieGraph

# 1. 创建 FastAPI 应用实例
app = FastAPI(
    title="电影知识图谱 API",
    description="这是一个用于查询电影及其演职人员图谱关系的后端服务",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有网页访问（本地测试专用）
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有请求方法 (GET, POST等)
    allow_headers=["*"],
)
# 2. 初始化数据库连接 (⚠️ 记得替换成你的真实密码)
URI = "neo4j://localhost:7687"
USER = "neo4j"
PASSWORD = "12345678"
kg_app = MovieGraph(URI, USER, PASSWORD)


# 3. 定义路由 (API 接口)
@app.get("/")
def read_root():
    return {"message": "欢迎来到电影知识图谱后端系统！API 运行正常。"}

@app.get("/api/person/{name}")
def get_person_movies(name: str):
    """
    接收前端传来的人物名称，返回他参与的电影列表
    """
    movies = kg_app.get_movies_by_person(name)
    if movies and len(movies) > 0:
        return {"status": "success", "data": movies}
    else:
        raise HTTPException(status_code=404, detail="No more movies found for this person.")

@app.get("/api/movie/{title}")
def get_movie_info(title: str):
    """
    根据输入的模糊关键字，返回所有匹配的电影列表
    """
    # 调用新的模糊搜索方法
    movies_data = kg_app.search_movies_fuzzy(title)

    # 只要列表里有数据，就返回成功
    if movies_data and len(movies_data) > 0:
        return {
            "status": "success",
            "data": movies_data  # 这里传递的是一个包含多部电影的列表
        }
    else:
        raise HTTPException(status_code=404, detail=f"图谱中未找到与 '{title}' 相关的电影")