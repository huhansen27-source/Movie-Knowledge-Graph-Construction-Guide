# Movie Knowledge Graph Construction Guide

A movie knowledge graph exploration system built with **Neo4j, FastAPI, and ECharts**. The project extracts movies, people, and cast/crew relationships from IMDb public datasets, models them as `Movie` and `Person` nodes connected by `PARTICIPATED_IN` relationships, and presents the result through an interactive force-directed graph in the browser.

![Graph Expanded](docs/images/graph-expanded.png)

## Overview

Movie data is naturally relational: actors work across many films, directors collaborate with recurring teams, and one production can connect to many other works through shared cast and crew. Traditional tabular views make these relationships difficult to explore visually.

This project stores the network in Neo4j, exposes graph queries through a FastAPI backend, and renders the results with the ECharts graph visualization engine. Users can search for a movie keyword, select the intended result when multiple matches are found, inspect the related cast and crew, and click person nodes to expand the graph with additional movies they participated in.

## Features

- **Fuzzy movie search**: Search movie titles by partial keyword matching.
- **Result disambiguation**: When a keyword matches multiple movies, the frontend shows selectable candidate buttons before rendering the graph.
- **Interactive knowledge graph**: Display a selected movie as the central node and connect it to related actors, directors, writers, producers, and other crew members.
- **Click-to-expand exploration**: Click a person node to asynchronously fetch and display other movies connected to that person.
- **Node deduplication and role merging**: Avoid duplicate nodes and merge multiple roles for the same person.
- **OpenAPI documentation**: FastAPI automatically generates Swagger documentation for backend endpoints.

## Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Data storage | Neo4j | Stores movies, people, and participation relationships using a native graph model |
| Backend | Python, FastAPI, Neo4j Python Driver | Provides RESTful APIs and executes Cypher queries |
| Frontend | HTML5, CSS3, JavaScript, ECharts 5.5 | Renders the dark glassmorphism interface and force-directed graph |
| Data processing | pandas | Extracts node and relationship CSV files from IMDb TSV datasets |

## System Architecture

The project follows a frontend-backend separation architecture:

- **Presentation Layer**: Handles search input, candidate selection, graph rendering, and interaction logic.
- **Service Layer**: Uses FastAPI to receive requests and the Neo4j Python Driver to execute Cypher queries.
- **Storage Layer**: Uses Neo4j to store `Movie`, `Person`, and `PARTICIPATED_IN` graph data.

![Architecture](docs/images/architecture.png)

## Data Model

The graph contains two main node labels and one core relationship type.

### Nodes

- `Movie`
  - `tconst`: IMDb movie identifier
  - `title`: movie title
  - `year`: release year
  - `genres`: movie genres

- `Person`
  - `nconst`: IMDb person identifier
  - `name`: person name
  - `birthYear`: birth year

### Relationship

- `(:Person)-[:PARTICIPATED_IN]->(:Movie)`
  - `role`: the person's role in the movie, such as `actor`, `actress`, `director`, `writer`, or `producer`

Example Neo4j graph scale:

- Nodes: 868,468
- Relationships: 1,538,570

![Neo4j Schema](docs/images/neo4j-schema.png)

## Project Structure

```text
Movie_KG_Project/
├── backend/
│   ├── main.py              # FastAPI application and API routes
│   └── neo4j_conn.py        # Neo4j connection and query wrapper
├── frontend/
│   └── index.html           # ECharts visualization frontend
├── docs/
│   └── images/              # README screenshots
├── preprocess.py            # IMDb TSV preprocessing script
├── generate_ppt.py          # Project presentation generator
├── movies_nodes.csv         # Movie node data
├── persons_nodes.csv        # Person node data
├── movie_person_edges.csv   # Person-movie relationship data
└── 启动知识图谱.bat          # Windows quick-start script
```

> Note: `name.basics.tsv`, `title.basics.tsv`, and `title.principals.tsv` are large raw IMDb dataset files. They are excluded from GitHub through `.gitignore`.

## Setup

### 1. Install dependencies

Python 3.10+ is recommended.

```bash
pip install fastapi uvicorn neo4j pandas
```

### 2. Prepare Neo4j

Create a local database in Neo4j Desktop. The default connection settings used by this project are:

```text
URI: neo4j://localhost:7687
USER: neo4j
PASSWORD: 12345678
```

If your Neo4j password is different, update the connection settings in `backend/main.py` and `backend/neo4j_conn.py`.

### 3. Generate CSV data

If you have the IMDb raw dataset files, place the following files in the project root:

```text
title.basics.tsv
title.principals.tsv
name.basics.tsv
```

Then run:

```bash
python preprocess.py
```

The script generates:

```text
movies_nodes.csv
movie_person_edges.csv
persons_nodes.csv
```

## Import Data Into Neo4j

Copy the three generated CSV files into the `import` directory of your active Neo4j database. Then run the following Cypher statements in Neo4j Browser.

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

## Run the Project

### 1. Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

After the backend starts, visit:

- API root: http://127.0.0.1:8000/
- Swagger documentation: http://127.0.0.1:8000/docs

![FastAPI Docs](docs/images/fastapi-docs.png)

### 2. Open the frontend

Open the following file directly in your browser:

```text
frontend/index.html
```

The frontend sends requests to:

```text
http://127.0.0.1:8000
```

## API Reference

### Health Check

```http
GET /
```

Checks whether the backend service is running.

### Search Movies

```http
GET /api/movie/{title}
```

Performs fuzzy movie title search and returns matched movies with their cast and crew.

### Get Person's Movies

```http
GET /api/person/{name}
```

Returns movies connected to a given person. The frontend uses this endpoint when a user clicks a person node to expand the graph.

## Screenshots

### Initial Search Interface

![Search Home](docs/images/search-home.png)

### Multiple Match Disambiguation

![Disambiguation](docs/images/disambiguation.png)

### Basic Graph Rendering

![Graph Basic](docs/images/graph-basic.png)

### Dynamic Graph Expansion

![Graph Expanded](docs/images/graph-expanded.png)

## Future Work

Future versions can integrate large language models with the existing Neo4j graph. The graph can provide structured retrieval context for a RAG workflow, enabling natural-language movie analysis, personalized recommendations, and richer explanations of collaboration networks.
