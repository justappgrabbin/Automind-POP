"""Read-only inventory of inspected development resources and integration boundaries."""
from __future__ import annotations

RESOURCES = [
    {
        "name": "autofit.js", "url": "https://github.com/Auto-Plugin/autofit.js",
        "inspected": "readme.en.md", "readme_sha": "80b95d2f6b2afed2777a21bc1a93ac58fdb9f98a",
        "native_role": "TypeScript proportional scaling for fixed-design desktop interfaces, with resize handling and exceptions.",
        "resonance_boundary": "Reference only. The current interface remains native responsive and phone-first; desktop canvas scaling is not a substitute for mobile layout.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "AI Knowledge Bank", "url": "https://github.com/Greatbeing/AI-Knowledge-Bank",
        "inspected": "README.md and repository root", "readme_sha": "d8d2974bbbfbd0dfcd23874cc12164022c2ad7a7",
        "native_role": "Knowledge, tools and cases vaults with cross-vault retrieval, validation, branching, merging and community evolution.",
        "resonance_boundary": "Architectural reference for traceable knowledge evolution. No Supabase, hosted endpoint, voting score or demo record is activated.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "BAM Engine", "url": "https://github.com/kganitis/bam-engine",
        "inspected": "README.md and repository root", "readme_sha": "07bde446aab1e6516145cc59385ba74c20531fa2",
        "native_role": "Vectorized Python/NumPy agent-based macroeconomic simulation of households, firms and banks with calibration and validation.",
        "resonance_boundary": "Candidate for a separately scoped economic simulation, not a resident scoring engine or a source of real-world economic predictions.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "Symbiotic Intelligence Ecosystem", "url": "https://github.com/HJH-asd/Symbiotic-Intelligence-Ecosystem-SIE",
        "inspected": "README.md and repository root", "readme_sha": "389e3e9fd971281a97b7dff31d79f2df5ddec265",
        "native_role": "Provisional conceptual research agenda for cooperation, power, ecological context, self-correction and testable hypotheses.",
        "resonance_boundary": "Governance/research reference only; its own source explicitly says it is not a validated architecture or deployed system.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "DRL via Evolution", "url": "https://github.com/Korosh-Rajaei/DRL_via_Evolution",
        "inspected": "README.md and notebook inventory", "readme_sha": "43d94851dd85e8fa261b2545e7baa3ef54bc20b7",
        "native_role": "Jupyter comparisons of REINFORCE, Cross-Entropy Method and Evolution Strategies on Pendulum-v1.",
        "resonance_boundary": "Method reference for comparative evaluator experiments. No training run or claim of improved resident assistance is made.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "Easel", "url": "https://github.com/ZJU-REAL/Easel",
        "inspected": "README_EN.md and repository root", "readme_sha": "0699c0ad6c0583f9a8da8d388da068ad3fa3df6a",
        "native_role": "Profile-driven content workspace joining discovery, planning, production, publishing and performance attribution through executable skills.",
        "resonance_boundary": "Reference for persistent resident profiles and reviewed agent workflows. No external account, model gateway or publishing connector is configured.",
        "status": "inspected; not integrated or executed",
    },
    {
        "name": "PostSider", "url": "https://github.com/lumizone/postsider",
        "inspected": "README.md and repository root", "readme_sha": "86b157fea12a235fb7c9ab7b01f77658d286b500",
        "native_role": "Self-hosted TypeScript social scheduling platform with approvals, API/MCP access, durable workflows and connector boundaries.",
        "resonance_boundary": "Reference for draft-first, human-approved publishing. AGPL-3.0 obligations and deployment credentials require separate review; nothing is published or connected.",
        "status": "inspected; not integrated or executed",
    },
]


def inventory() -> dict:
    return {
        "resources": RESOURCES,
        "inspection_date": "2026-11-30",
        "method": "Read-only GitHub repository-root and native README inspection.",
        "boundary": "Source presence, inspection, integration, runtime testing and resident usability are distinct states.",
    }
