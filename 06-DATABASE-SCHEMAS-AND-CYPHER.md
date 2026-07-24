# Database & Graph Schemas

## Overview

CIN utilizes a multi-model storage paradigm:
1. **Neo4j**: Primary Graph Database for 10B+ relationships, temporal graph traversals, and multi-hop reasoning.
2. **PostgreSQL + PostGIS**: Relational transactional metadata, spatial coordinates, officer assignments, and audit triggers.
3. **Qdrant**: High-dimensional vector database for FIR text embeddings, MO embeddings, and perceptual evidence hashing.
4. **Redis**: Cache, session management, real-time alert pub/sub, and temporal state cache.

---

## 1. Neo4j Cypher Schema & Constraints

```cypher
// CREATE CONSTRAINTS & INDEXES
CREATE CONSTRAINT unique_fir_id IF NOT EXISTS FOR (f:FIR) REQUIRE f.id IS UNIQUE;
CREATE CONSTRAINT unique_person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT unique_vehicle_id IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.registration_number IS UNIQUE;
CREATE CONSTRAINT unique_location_id IF NOT EXISTS FOR (l:Location) REQUIRE l.id IS UNIQUE;
CREATE CONSTRAINT unique_gang_id IF NOT EXISTS FOR (g:Gang) REQUIRE g.id IS UNIQUE;

CREATE INDEX fir_timestamp_idx IF NOT EXISTS FOR (f:FIR) ON (f.incident_date);
CREATE INDEX person_name_idx IF NOT EXISTS FOR (p:Person) ON (p.full_name);
CREATE VECTOR INDEX fir_embedding_idx IF NOT EXISTS FOR (f:FIR) ON (f.embedding)
OPTIONS {indexConfig: {`vector.dimensions`: 1536, `vector.similarity_function`: 'cosine'}};

// SAMPLE CYPHER GRAPH MUTATION (FIR Ingestion with Temporal Edges)
MERGE (f:FIR {id: $fir_id})
ON CREATE SET 
    f.fir_number = $fir_number,
    f.police_station = $ps_name,
    f.incident_date = datetime($incident_date),
    f.act_sections = $act_sections,
    f.created_at = datetime()

MERGE (p:Person {id: $suspect_id})
ON CREATE SET 
    p.full_name = $suspect_name,
    p.aliases = $aliases,
    p.aadhaar_hash = $aadhaar_hash

MERGE (l:Location {id: $loc_id})
ON CREATE SET 
    l.district = $district,
    l.latitude = $lat,
    l.longitude = $lon

MERGE (p)-[r:ACCUSED_IN {
    role: "PRIMARY_ACCUSED",
    valid_from: datetime($incident_date),
    confidence_score: 0.95
}]->(f)

MERGE (f)-[:OCCURRED_AT {timestamp: datetime($incident_date)}]->(l);
```

---

## 2. PostgreSQL Relational DDL (`schema.sql`)

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- Cases Table
CREATE TABLE IF NOT EXISTS cases (
    case_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    fir_number VARCHAR(64) UNIQUE NOT NULL,
    police_station VARCHAR(128) NOT NULL,
    district VARCHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'INVESTIGATING',
    registered_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Evidence Ledger Table
CREATE TABLE IF NOT EXISTS evidence_items (
    evidence_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    file_name VARCHAR(255) NOT NULL,
    file_hash CHAR(64) NOT NULL, -- SHA-256
    storage_path VARCHAR(512) NOT NULL,
    evidence_type VARCHAR(32) NOT NULL, -- VIDEO, AUDIO, DOCUMENT, FORENSIC
    uploaded_by VARCHAR(64) NOT NULL,
    collected_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Spatial Locations Table
CREATE TABLE IF NOT EXISTS crime_locations (
    location_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES cases(case_id),
    address_text TEXT,
    geom GEOMETRY(Point, 4326),
    district VARCHAR(64)
);

CREATE INDEX idx_crime_geom ON crime_locations USING GIST(geom);
```

---

## 3. Qdrant Vector Payload Schema (`qdrant_config.json`)

```json
{
  "collection_name": "fir_crime_embeddings",
  "vectors": {
    "size": 1536,
    "distance": "Cosine"
  },
  "payload_schema": {
    "fir_id": "keyword",
    "district": "keyword",
    "incident_year": "integer",
    "modus_operandi_tags": "keyword",
    "risk_level": "keyword"
  }
}
```
