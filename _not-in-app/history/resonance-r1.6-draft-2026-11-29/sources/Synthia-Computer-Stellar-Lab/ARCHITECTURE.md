# Architecture — Stellar Proximology on the Synthia Computer

## Identity
**Stellar Proximology is the scientific laboratory.** It owns research questions, experiments, observations, evidence states, findings, and publication.

**Synthia is the computer/orchestration capability.** The Synthia Computer is the operator surface around the lab: it knows the registered ecosystem, can route supported local actions, index the workspace, navigate the existing lab, and rebuild the public research site.

**FileUploadUtility remains the working laboratory foundation.** Its existing authentication, Human Design/birth-chart tooling, consciousness agents, embodiment/field systems, sentence systems, file upload/processing, wisdom library, storage, and existing UI pages are preserved and remain accessible in the same application.

## Three surfaces
1. **Internal Lab / Synthia Computer** (`:8501`): authenticated operator, research registry, evidence archive, system registry, existing FileUploadUtility tools.
2. **Public Stellar Site** (`:8081/stellar/`): supplied Stellar Proximology site plus reviewed published findings.
3. **System Registry** (`data/stellar/system_registry.json`): local map of ecosystem systems, roles, status, and invokable actions.

## Evidence pipeline
Research question → hypothesis → experiment → observation → finding → evidence state → reviewed public publication.

Evidence states are: **Predicted → Observed → Replicated → Generalized → Established**.

## Conversation routing
The Synthia Computer chat uses a local action router. It currently supports laboratory status, experiment creation/listing, findings listing, site rebuilding, system registry inspection, workspace indexing, and navigation to existing lab pages. It deliberately does not execute arbitrary shell text received in chat.

The router is implemented in `stellar_lab/orchestrator.py` and can be extended with explicit adapters as other ecosystem apps are added to the Linux environment.
