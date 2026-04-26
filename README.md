# Movie Knowledge Graph Construction Guide

一个基于 **Neo4j + FastAPI + ECharts** 的电影知识图谱探索系统。项目从 IMDb 公开数据集中抽取电影、人物与演职关系，构建 `Movie`、`Person` 节点以及 `PARTICIPATED_IN` 关系，并通过网页端的力导向图实现电影宇宙的交互式浏览。

![Graph Expanded](docs/images/graph-expanded.png)

## 项目简介

传统表格数据很难直观表达电影、演员、导演、编剧等对象之间的复杂协作关系。本项目使用 Neo4j 图数据库存储关系网络，FastAPI 提供 RESTful 查询接口，前端使用 ECharts Graph 组件渲染可交互的力导向图。

用户可以输入电影关键词，系统会进行模糊搜索；如果匹配到多个电影，会先展示候选列表供用户选择。选定电影后，页面会以中心电影为核心展示相关演职人员；点击人物节点后，还可以继续展开该人物参与过的其他电影，实现从单个电影到更大协作网络的动态漫游。

## 核心功能

- **电影模糊搜索**：支持通过关键词搜索电影标题。
- **多结果消歧**：当关键词命中多部电影时，前端展示候选按钮，避免直接生成混乱图谱。
- **知识图谱可视化**：以电影为中心节点，展示演员、导演、编剧等演职人员关系。
- **点击展开节点**：点击人物节点后，异步查询该人物参与过的其他电影并注入现有图谱。
- **节点去重与关系合并**：同一人物或电影不会重复绘制，多重角色会合并展示。
- **OpenAPI 文档**：FastAPI 自动生成接口文档，便于调试和二次开发。

## 技术栈

| 层级 | 技术 | 说明 |
| --- | --- | --- |
| 数据层 | Neo4j | 存储电影、人物和演职关系，使用 Cypher 查询 |
| 后端 | Python, FastAPI, Neo4j Python Driver | 提供电影搜索和人物扩展查询接口 |
| 前端 | HTML5, CSS3, JavaScript, ECharts 5.5 | 渲染暗色玻璃拟态 UI 和力导向图 |
| 数据处理 | pandas | 从 IMDb TSV 数据中抽取节点和关系 CSV |

## 系统架构

项目采用前后端分离架构：

- **Presentation Layer**：前端页面负责搜索输入、候选结果展示和 ECharts 图谱渲染。
- **Service Layer**：FastAPI 接收请求，调用 Neo4j Driver 执行 Cypher 查询。
- **Storage Layer**：Neo4j 存储 `Movie`、`Person` 节点及 `PARTICIPATED_IN` 关系。

![Architecture](docs/images/architecture.png)

## 数据模型

图数据库中包含两类核心节点和一种核心关系：

### 节点

- `Movie`
  - `tconst`：IMDb 电影 ID
  - `title`：电影标题
  - `year`：上映年份
  - `genres`：电影类型

- `Person`
  - `nconst`：IMDb 人物 ID
  - `name`：人物姓名
  - `birthYear`：出生年份

### 关系

- `(:Person)-[:PARTICIPATED_IN]->(:Movie)`
  - `role`：人物在电影中的角色，例如 actor、actress、director、writer、producer 等。

Neo4j 中的实际图谱规模示例：

- Nodes：868,468
- Relationships：1,538,570

![Neo4j Schema](docs/images/neo4j-schema.png)

## 项目结构

```text
Movie_KG_Project/
├── backend/
│   ├── main.py              # FastAPI 入口与 API 路由
│   └── neo4j_conn.py        # Neo4j 连接与查询封装
├── frontend/
│   └── index.html           # ECharts 可视化前端
├── docs/
│   └── images/              # README 截图资源
├── preprocess.py            # IMDb TSV 数据预处理脚本
├── generate_ppt.py          # 项目展示 PPT 生成脚本
├── movies_nodes.csv         # 电影节点数据
├── persons_nodes.csv        # 人物节点数据
├── movie_person_edges.csv   # 人物-电影关系数据
└── 启动知识图谱.bat          # Windows 快速启动脚本
```

> 注意：`name.basics.tsv`、`title.basics.tsv`、`title.principals.tsv` 是 IMDb 原始大文件，体积较大，已通过 `.gitignore` 排除，不直接上传到 GitHub。

## 环境准备

### 1. 安装依赖

建议使用 Python 3.10+。

```bash
pip install fastapi uvicorn neo4j pandas
```

### 2. 准备 Neo4j

在 Neo4j Desktop 中创建本地数据库，默认连接配置如下：

```text
URI: neo4j://localhost:7687
USER: neo4j
PASSWORD: 12345678
```

如果你的 Neo4j 密码不同，请修改 `backend/main.py` 和 `backend/neo4j_conn.py` 中的连接配置。

### 3. 生成 CSV 数据

如果你有 IMDb 原始数据文件，请将以下文件放在项目根目录：

```text
title.basics.tsv
title.principals.tsv
name.basics.tsv
```

然后运行：

```bash
python preprocess.py
```

脚本会生成：

```text
movies_nodes.csv
movie_person_edges.csv
persons_nodes.csv
```

## 导入 Neo4j

将三个 CSV 文件复制到 Neo4j 当前数据库的 `import` 目录，然后在 Neo4j Browser 中依次执行：

```cypher
CREATE CONSTRAINT movie_tconst IF NOT EXISTS
FOR (m:Movie) REQUIRE m.tconst IS UNIQUE;

CREATE CONSTRAINT person_nconst IF NOT EXISTS
FOR (p:Person) REQUIRE p.nconst IS UNIQUE;
```

```cypher
LOAD CSV WITH HEADERS FROM 'file:///movies_nodes.csv' AS row
CREATE (:Movie {
  tconst: row.tconst,
  title: row.primaryTitle,
  year: toInteger(toFloat(row.startYear)),
  genres: row.genres
});
```

```cypher
LOAD CSV WITH HEADERS FROM 'file:///persons_nodes.csv' AS row
CREATE (:Person {
  nconst: row.nconst,
  name: row.primaryName,
  birthYear: toInteger(toFloat(row.birthYear))
});
```

```cypher
LOAD CSV WITH HEADERS FROM 'file:///movie_person_edges.csv' AS row
MATCH (p:Person {nconst: row.nconst})
MATCH (m:Movie {tconst: row.tconst})
CREATE (p)-[:PARTICIPATED_IN {role: row.category}]->(m);
```

## 运行项目

### 1. 启动后端

```bash
cd backend
uvicorn main:app --reload --port 8000
```

后端启动后可以访问：

- API 根路径：http://127.0.0.1:8000/
- Swagger 文档：http://127.0.0.1:8000/docs

![FastAPI Docs](docs/images/fastapi-docs.png)

### 2. 打开前端

直接用浏览器打开：

```text
frontend/index.html
```

前端默认请求：

```text
http://127.0.0.1:8000
```

## API 说明

### 根路径

```http
GET /
```

用于检查后端服务是否正常运行。

### 搜索电影

```http
GET /api/movie/{title}
```

根据电影标题关键词进行模糊搜索，返回匹配电影及其演职人员。

### 查询人物作品

```http
GET /api/person/{name}
```

根据人物姓名查询其参与过的电影，用于前端点击人物节点后的动态展开。

## 界面展示

### 初始搜索界面

![Search Home](docs/images/search-home.png)

### 多结果消歧

![Disambiguation](docs/images/disambiguation.png)

### 基础图谱渲染

![Graph Basic](docs/images/graph-basic.png)

### 点击人物后的动态图谱扩展

![Graph Expanded](docs/images/graph-expanded.png)

## 未来展望

后续可以在现有图数据库基础上接入大语言模型，将 Neo4j 中的结构化关系作为 RAG 检索上下文，生成自然语言影人分析、电影推荐理由、合作网络解读等内容，让系统从图谱浏览工具进一步演进为智能电影知识助手。
