# Zero-Trust Security, ABAC/RBAC & Audit Architecture

## Overview

Deploying an AI-driven police intelligence platform for the government of Karnataka requires defense-in-depth security, strict compliance with the Bharatiya Nagarik Suraksha Sanhita (BNSS) / Information Technology Act, and mathematical non-repudiation.

```
       ┌────────────────────────────────────────────────────────┐
       │             CLIENT / OFFICER REQUEST                   │
       └───────────────────────────┬────────────────────────────┘
                                   │ (TLS 1.3 + Client Cert)
       ┌───────────────────────────▼────────────────────────────┐
       │              ZERO-TRUST GATEWAY & ABAC EVAL            │
       │  - mTLS Peer Verification                              │
       │  - JWT Claims + Station Clearance                      │
       │  - Role / Rank Clearance Check (Casbin ABAC)           │
       └───────────────────────────┬────────────────────────────┘
                                   │
       ┌───────────────────────────▼────────────────────────────┐
       │             PROMPT INJECTION & GUARDRAILS              │
       │  - Adversarial Prefix Filtering                        │
       │  - Data Leakage Prevention (PII Redaction)             │
       └───────────────────────────┬────────────────────────────┘
                                   │
       ┌───────────────────────────▼────────────────────────────┐
       │             CRYPTOGRAPHIC AUDIT LEDGER                 │
       │  - Immutable Hash-Chained Log (SHA-256)                │
       └────────────────────────────────────────────────────────┘
```

---

## Attribute-Based Access Control (ABAC) Policy Matrix

| User Role / Rank | Jurisdiction | Case Access Level | Evidence Decryption | AI Agent Access |
|------------------|--------------|-------------------|----------------------|-----------------|
| **Constable** | Sub-station | Assigned FIRs only | Metadata only | Query FIR history |
| **Sub-Inspector (PSI)** | Station-wide | Station FIRs | Full file access | Standard Multi-Agent |
| **Inspector (PI)** | Circle-wide | Circle FIRs + Cross-station | Full file access | Counterfactual Sim |
| **Superintendent (SP/DGP)** | District / State | State-wide Unrestricted | Full + Wiretap access | Full Admin + AI Twin |
| **Prosecutor** | Judicial District | Charge-sheeted Cases | Court-admissible files | AI Prosecutor Assistant |

---

## Immutable Hash-Chained Audit Ledger (`crates/cin-audit/src/ledger.rs`)

Every query, AI output, and user decision is appended to a cryptographic Merkle-like hash chain.

```rust
use sha2::{Sha256, Digest};
use serde::{Serialize, Deserialize};
use std::time::{SystemTime, UNIX_EPOCH};

#[derive(Serialize, Deserialize, Debug, Clone)]
pub struct AuditEntry {
    pub sequence_id: u64,
    pub timestamp: u64,
    pub user_id: String,
    pub action: String,
    pub query_hash: String,
    pub previous_block_hash: String,
    pub current_block_hash: String,
}

pub struct AuditLedger {
    last_hash: String,
    sequence: u64,
}

impl AuditLedger {
    pub fn new(genesis_hash: &str) -> Self {
        Self {
            last_hash: genesis_hash.to_string(),
            sequence: 0,
        }
    }

    pub fn record_action(&mut self, user_id: &str, action: &str, query_content: &str) -> AuditEntry {
        self.sequence += 1;
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs();

        let mut hasher = Sha256::new();
        hasher.update(query_content.as_bytes());
        let query_hash = format!("{:x}", hasher.finalize());

        let mut block_hasher = Sha256::new();
        let payload = format!("{}:{}:{}:{}:{}", self.sequence, timestamp, user_id, action, self.last_hash);
        block_hasher.update(payload.as_bytes());
        let current_block_hash = format!("{:x}", block_hasher.finalize());

        let entry = AuditEntry {
            sequence_id: self.sequence,
            timestamp,
            user_id: user_id.to_string(),
            action: action.to_string(),
            query_hash,
            previous_block_hash: self.last_hash.clone(),
            current_block_hash: current_block_hash.clone(),
        };

        self.last_hash = current_block_hash;
        entry
    }
}
```
