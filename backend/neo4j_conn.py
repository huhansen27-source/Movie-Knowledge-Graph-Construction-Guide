from neo4j import GraphDatabase


class MovieGraph:
    """
    这是一个用于连接和操作 Neo4j 电影知识图谱的类。
    我们将所有与数据库交互的逻辑都封装在这里面，方便后续主程序调用。
    """

    def __init__(self, uri, user, password):
        """
        初始化连接。
        :param uri: 数据库的地址 (通常是 neo4j://localhost:7687)
        :param user: 用户名 (默认是 neo4j)
        :param password: 你在创建数据库时设置的密码
        """
        try:
            # 创建一个驱动程序实例，它是线程安全的，在整个应用生命周期中只需要创建一次
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            print("驱动程序初始化成功！")
        except Exception as e:
            print(f"驱动程序初始化失败: {e}")

    def close(self):
        """
        关闭数据库连接。在程序结束时调用是个好习惯。
        """
        if self.driver:
            self.driver.close()
            print("数据库连接已关闭。")

    def test_connection(self):
        """
        测试函数：尝试从数据库中查询电影的总数。
        """
        # 这是一句 Cypher 查询语句
        query = "MATCH (m:Movie) RETURN count(m) AS movie_count"

        # 使用 with 语句开启一个会话 (Session)，它会在执行完毕后自动关闭
        with self.driver.session() as session:
            # 执行查询
            result = session.run(query)
            # 提取单行结果
            record = result.single()

            if record:
                print(f"🎉 成功连通数据库！你的图谱中目前共有 {record['movie_count']} 部电影。")
            else:

                print("查询未返回任何结果，请检查图谱中是否有数据。")

    def get_movies_by_person(self, person_name):
        """
        根据人物名称，查询他参与过的其他电影
        """
        query = """
        MATCH (p:Person {name: $person_name})-[r:PARTICIPATED_IN]->(m:Movie)
        RETURN m.title AS title, 
               m.year AS year, 
               m.genres AS genres,
               r.role AS role
        LIMIT 15
        """
        with self.driver.session() as session:
            result = session.run(query, person_name=person_name)
            movies = []
            for record in result:
                movies.append({
                    "title": record["title"],
                    "year": record["year"],
                    "genres": record["genres"],
                    "role": record["role"]
                })
            return movies

    def search_movies_fuzzy(self, keyword):
        """
        模糊查询电影：忽略大小写，并支持部分匹配。
        如果匹配到多个，最多返回 10 个最相关的结果。
        """
        # 使用 toLower() 忽略大小写，使用 CONTAINS 实现模糊包含
        query = """
        MATCH (m:Movie)
        WHERE toLower(m.title) CONTAINS toLower($keyword)
        OPTIONAL MATCH (p:Person)-[r:PARTICIPATED_IN]->(m)
        RETURN m.title AS title, 
               m.year AS year, 
               m.genres AS genres,
               collect({name: p.name, role: r.role}) AS cast_and_crew
        LIMIT 10
        """

        with self.driver.session() as session:
            result = session.run(query, keyword=keyword)
            movies = []
            for record in result:
                if record["title"]:
                    movies.append({
                        "title": record["title"],
                        "year": record["year"],
                        "genres": record["genres"],
                        "cast_and_crew": record["cast_and_crew"]
                    })
            return movies  # 注意：这里返回的是一个电影列表 (List)
# ==========================================
# 下面的代码块只有当你直接运行这个文件时才会执行。
# 这非常适合用来做最初的连通性测试。
# ==========================================
if __name__ == "__main__":
    # ⚠️ 请修改这里的密码，换成你在 Neo4j Desktop 中设置的真实密码
    URI = "neo4j://localhost:7687"
    USER = "neo4j"
    PASSWORD = "12345678"  # 例如 "12345678"

    # 实例化我们的图谱连接类
    kg_app = MovieGraph(URI, USER, PASSWORD)

    try:
        # 运行测试查询
        kg_app.test_connection()
    finally:
        # 确保最后关闭连接
        kg_app.close()