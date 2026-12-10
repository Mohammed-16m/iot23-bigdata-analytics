# IoT-23 Common Data Dictionary

## 1. Purpose

This document defines the common data structure used by all three team members.

The objective is to ensure that MongoDB, Neo4j, and Redis use consistent data.

## 2. Source Dataset

The project uses the original IoT-23 dataset and its Zeek/Bro connection logs.

The original dataset contains 23 columns. Two additional columns are added to preserve data provenance:

- `scenario`: identifies the IoT-23 scenario.
- `source_file`: identifies the original source file.

## 3. Common Schema

| Column | Proposed Type | Description |
|---|---|---|
| ts | Float64 | Connection timestamp |
| uid | String | Unique connection identifier |
| id.orig_h | String | Origin IP address |
| id.orig_p | Int64 | Origin port |
| id.resp_h | String | Responder IP address |
| id.resp_p | Int64 | Responder port |
| proto | String | Network protocol |
| service | String | Application service |
| duration | Float64 | Connection duration |
| orig_bytes | Int64 | Bytes sent by origin |
| resp_bytes | Int64 | Bytes sent by responder |
| conn_state | String | Connection state |
| local_orig | Boolean | Whether origin is local |
| local_resp | Boolean | Whether responder is local |
| missed_bytes | Int64 | Number of missed bytes |
| history | String | Connection history |
| orig_pkts | Int64 | Packets sent by origin |
| orig_ip_bytes | Int64 | IP bytes sent by origin |
| resp_pkts | Int64 | Packets sent by responder |
| resp_ip_bytes | Int64 | IP bytes sent by responder |
| tunnel_parents | String | Tunnel parent information |
| label | String | Traffic classification label |
| detailed-label | String | Detailed traffic label |
| scenario | String | IoT-23 scenario identifier |
| source_file | String | Original source filename |

**Important:** These are proposed types. They must be checked against the original files before final validation.

## 4. Data Quality Rules

1. Preserve the original column names.
2. Preserve the original labels.
3. Represent missing values as null, not zero.
4. Validate numeric and Boolean values before conversion.
5. Keep the `scenario` and `source_file` columns.
6. Do not silently remove invalid records; document any exclusions.
7. Avoid loading the entire dataset into memory.

## 5. Shared Exchange Format

The proposed common exchange format is **Parquet**, preferably partitioned by scenario.

All members must agree on the schema before database imports.

## 6. Database Usage

- **MongoDB:** Stores cleaned network connection documents.
- **Neo4j:** Uses IP addresses and connections to build a graph.
- **Redis:** Stores counters, statistics, and frequently accessed information.

## 7. Schema Changes

Any modification to column names, types, or meanings must be discussed and approved by all three members before implementation.
