# Voice Assistant Module (Independent)

This module is isolated and does not modify existing MES modules.

## Scope
- New code lives only in `apps/voice_assistant`
- Existing `core/` and `mes_backend/` are untouched
- Data access is read-only using captured HAR dataset (default)

## Supported Query Types
- Production status (DPR/summary)
- Planning status (plan entries, to-do dashboard)
- Cut plan roll allocation
- Fabric required (estimated from planning/order fields)
- Active cut plan
- Cut plan algorithm explanation
- Marker roll mapping (from allocation snapshots)
- Leftover/remnant estimate
- Fabric utilization estimate
- Spreading deviation summary
- Fabric shortage check
- Machine operation/diagnostics (knowledge-based)

## Run

```bash
cd /Users/kuwarakshat/Documents/INTERNSHIP/MES-PY-repo/apps/voice_assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api_layer.app:app --host 0.0.0.0 --port 8010 --reload
```

Quick start script:

```bash
cd /Users/kuwarakshat/Documents/INTERNSHIP/MES-PY-repo/apps/voice_assistant
./scripts/run_local.sh
```

## APIs
- `GET /` - basic service info
- `GET /voice/health`
- `POST /voice/query`
- `POST /voice/query-audio`

## Example Query (text)

```bash
curl -X POST http://127.0.0.1:8010/voice/query \
  -H "Content-Type: application/json" \
  -d '{"query_text":"Show roll allocation for cut order C102","include_voice":false}'
```

Run smoke checks:

```bash
cd /Users/kuwarakshat/Documents/INTERNSHIP/MES-PY-repo/apps/voice_assistant
./scripts/smoke_test.sh
```

## Data Source
Default HAR path:
`/Users/kuwarakshat/Documents/INTERNSHIP/CHEERSAGAR/extracted_json/requests_responses_full.json`

Override via `.env`:
- `VOICE_DATA_SOURCE_MODE=har`
- `VOICE_HAR_JSON_PATH=...`
