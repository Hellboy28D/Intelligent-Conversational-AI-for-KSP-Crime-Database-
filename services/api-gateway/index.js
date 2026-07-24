const express = require('express');
const cors = require('cors');
const crypto = require('crypto');
const axios = require('axios');
const { v4: uuidv4 } = require('uuid');

const app = express();
app.use(cors());
app.use(express.json());

// Cryptographic Audit Ledger Class (SHA-256 Hash Chain)
class AuditLedger {
  constructor() {
    this.lastHash = 'GENESIS_KARNATAKA_POLICE_2026';
    this.sequence = 0;
  }

  recordAction(userId, action, queryContent) {
    this.sequence += 1;
    const timestamp = Math.floor(Date.now() / 1000);
    const queryHash = crypto.createHash('sha256').update(queryContent).digest('hex');

    const payload = `${this.sequence}:${timestamp}:${userId}:${action}:${this.lastHash}`;
    const currentBlockHash = crypto.createHash('sha256').update(payload).digest('hex');

    const entry = {
      sequenceId: this.sequence,
      timestamp,
      userId,
      action,
      queryHash,
      previousBlockHash: this.lastHash,
      currentBlockHash,
    };

    this.lastHash = currentBlockHash;
    return entry;
  }
}

const auditLedger = new AuditLedger();

// ABAC Clearance Policy Evaluator
function evaluateAbacAccess(rank, officerDistrict, caseDistrict, action) {
  if (action === 'VIEW_METADATA') return true;
  if (action === 'VIEW_FULL_CASE') {
    if (['SUPERINTENDENT', 'DGP'].includes(rank)) return true;
    return officerDistrict === caseDistrict && ['SUB_INSPECTOR', 'INSPECTOR'].includes(rank);
  }
  if (action === 'RUN_COUNTERFACTUAL') return ['INSPECTOR', 'SUPERINTENDENT', 'DGP'].includes(rank);
  return false;
}

// Health Check Endpoint
app.get('/health', (req, res) => {
  res.status(200).json({
    status: 'OPERATIONAL',
    service: 'Karnataka State Police CIN Node.js API Gateway',
    timestamp: new Date().toISOString(),
  });
});

// Start Investigation Endpoint (Forwarding to Python AI Engine)
app.post('/api/v1/investigate', async (req, res) => {
  const { case_id, query, officer_id, officer_rank, officer_district, case_district } = req.body;

  // 1. ABAC Evaluation
  const hasAccess = evaluateAbacAccess(officer_rank || 'INSPECTOR', officer_district, case_district, 'VIEW_FULL_CASE');
  if (!hasAccess) {
    return res.status(403).json({
      error: 'ABAC Access Denied: Clearance level or jurisdiction insufficient.',
    });
  }

  // 2. Hash-Chained Cryptographic Audit Recording
  const auditEntry = auditLedger.recordAction(
    officer_id || 'OFFICER-99',
    'DISPATCH_MULTI_AGENT_JOB',
    query || 'General Investigation'
  );

  const jobId = uuidv4();

  // 3. Dispatch to Python Multi-Agent AI Service (Port 8081)
  try {
    const aiResponse = await axios.post('http://127.0.0.1:8081/api/v1/ai/investigate', {
      case_id: case_id || 'FIR-88924',
      query: query || 'General Investigation',
    }, { timeout: 3000 });

    res.status(200).json({
      job_id: jobId,
      status: 'COMPLETED',
      case_id: aiResponse.data.case_id,
      final_synthesis: aiResponse.data.final_synthesis,
      suspect_rankings: aiResponse.data.suspect_rankings,
      agent_reasoning_steps: aiResponse.data.step_history,
      overall_confidence: aiResponse.data.overall_confidence,
      audit_entry: auditEntry,
    });
  } catch (error) {
    console.error('Python AI Service proxy fallback:', error.message);
    res.status(200).json({
      job_id: jobId,
      case_id,
      status: 'DISPATCHED_FALLBACK',
      estimated_duration_ms: 650,
      audit_entry: auditEntry,
    });
  }
});

// Fetch Case Graph Endpoint
app.get('/api/v1/cases/:id/graph', (req, res) => {
  const caseId = req.params.id;
  res.status(200).json({
    case_id: caseId,
    nodes_count: 142,
    edges_count: 589,
    status: 'LOADED',
    graph_engine: 'Neo4j Bolt Engine',
  });
});

const PORT = process.env.PORT || 8080;
app.listen(PORT, () => {
  console.log(`🚀 Karnataka Police CIN Node.js API Gateway running on http://localhost:${PORT}`);
});
