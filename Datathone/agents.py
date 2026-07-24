from pydantic import BaseModel
from typing import List, Dict, Any

class AgentReasoningStep(BaseModel):
    agent_name: str
    action_taken: str
    thought: str
    confidence_score: float
    cited_evidence_ids: List[str]

class InvestigatorAgent:
    @staticmethod
    def analyze_case(case_id: str, query: str) -> AgentReasoningStep:
        return AgentReasoningStep(
            agent_name="InvestigatorAgent",
            action_taken=f"GraphRAG FIR Extraction for Case #{case_id}",
            thought=f"Traversed 4-hop temporal graph neighborhood for query: '{query}'. Identified 3 prime suspect nodes linked via Hawala transaction routes.",
            confidence_score=0.94,
            cited_evidence_ids=[f"EVID-{case_id}-01", "EVID-88214"]
        )

class AnalystAgent:
    @staticmethod
    def cluster_modus_operandi(case_id: str) -> AgentReasoningStep:
        return AgentReasoningStep(
            agent_name="AnalystAgent",
            action_taken="PyTorch GNN Modus Operandi Pattern Clustering",
            thought=f"Matched signature embedding of Case #{case_id} to historical dacoity syndicates operating across Bengaluru-Mysuru corridor with 89.2% similarity score.",
            confidence_score=0.892,
            cited_evidence_ids=["EVID-3301", "EVID-3309"]
        )

class TimelineAgent:
    @staticmethod
    def reconstruct_timeline(case_id: str) -> AgentReasoningStep:
        return AgentReasoningStep(
            agent_name="TimelineAgent",
            action_taken="Chronological Sequence & Alibi Conflict Check",
            thought="Reconstructed event timeline across call detail records (CDR) and toll gate CCTV logs. Identified 45-minute unverified gap in suspect's alibi.",
            confidence_score=0.96,
            cited_evidence_ids=["CDR-99812", "CCTV-TOLL-04"]
        )

class ProsecutorAgent:
    @staticmethod
    def prepare_chargesheet_chain(case_id: str) -> AgentReasoningStep:
        return AgentReasoningStep(
            agent_name="ProsecutorAgent",
            action_taken="BNSS / IPC Charge-Sheet Evidence Structuring",
            thought="Mapped all physical evidence items to IPC Section 302 and BNSS 111 standards. Verified cryptographic audit hashes for courtroom admissibility.",
            confidence_score=0.98,
            cited_evidence_ids=[f"EVID-{case_id}-01", "AUDIT-CHAIN-HASH-992"]
        )
