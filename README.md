# IoT-23 Big Data Analytics

## 1. Project Overview

This project focuses on Big Data Analytics using the IoT-23 dataset. It aims to analyze network traffic and identify malicious and benign IoT activities.

The project uses three database technologies:

- **MongoDB:** Store and manage network connection records.
- **Neo4j:** Represent relationships between IP addresses and network activities.
- **Redis:** Manage fast counters, statistics, and temporary data.

## 2. Team Organization

The project is developed by a team of three members.

| Member | Responsibility |
|---|---|
| Member 1 | Data exploration, ingestion, cleaning, MongoDB |
| Member 2 | Graph modeling and Neo4j |
| Member 3 | Redis structures, statistics, and integration |

## 3. Dataset

The project uses the original IoT-23 dataset.

The dataset contains 23 scenarios of IoT network traffic. The team performs its own data extraction, cleaning, validation, and transformation.

Preprocessed datasets are not used as a replacement for the original data.

## 4. Technologies

- Python
- MongoDB
- Neo4j
- Redis
- Docker
- Git and GitHub
- Apache Parquet
- Jupyter Notebook / Kaggle

## 5. Project Structure

```text
iot23-bigdata-analytics/
├── dashboard/
├── data/
├── docs/
├── integration/
├── src/
│   ├── mongodb/
│   ├── neo4j/
│   └── redis/
├── tests/
│   ├── mongodb/
│   ├── neo4j/
│   └── redis/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 6. Data Workflow

1. Explore the original IoT-23 dataset.
2. Extract and clean the required data.
3. Validate the common data schema.
4. Export cleaned data in a shared format.
5. Import data into MongoDB, Neo4j, and Redis.
6. Integrate the databases.
7. Perform analytics and classification.
8. Test and document the results.

## 7. Collaboration

Each member works on a separate Git branch. Changes are submitted through Pull Requests and reviewed before merging into `main`.

## 8. Project Status

Initial repository structure created. Development and database integration are in progress.
