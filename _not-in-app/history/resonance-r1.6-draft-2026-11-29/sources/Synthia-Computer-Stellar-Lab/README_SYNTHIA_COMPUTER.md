# Synthia Computer — Stellar Proximology Laboratory

This build keeps **FileUploadUtility** as the working laboratory and adds a Stellar Proximology operating layer around it.

## What opens
- **Port 8501** — Synthia Computer / internal Stellar laboratory
- **Port 8081** — generated public Stellar Proximology research site

## Added operating surfaces
- Synthia Computer conversational command surface
- Stellar experiment registry
- Observation capture
- Findings/evidence archive using Predicted → Observed → Replicated → Generalized → Established
- System/ecosystem registry
- Public-site builder that injects reviewed findings into the supplied Stellar site
- Local workspace index
- Existing FileUploadUtility laboratory pages remain in the same app

## Run in Linux container
```bash
docker compose up --build
```
Then open `http://localhost:8501`.

## Local run
```bash
pip install -r requirements.txt
./start-synthia-computer.sh
```

## Important behavior
The conversational operator only invokes **registered local actions**. It does not execute arbitrary shell commands from chat. This makes the router extensible without turning the UI into an unauthenticated command-execution surface.

## Data
Runtime research data is stored in `data/stellar/stellar_lab.db`. The original uploaded user account database and historical uploaded-image cache were intentionally not duplicated into this deliverable. The existing lab code remains intact.
