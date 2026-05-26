# Repository Audit Report
## Chemicon Group China Plant — 2026-05-25

---

## EXISTING REPOSITORIES (Verified on GitHub)

| # | Repository | Stars | Language | License | Clone URL |
|---|-----------|-------|----------|---------|-----------|
| 1 | DanWBR/dwsim | ⭐495 | C#/VB.NET | Apache-2.0 | https://github.com/DanWBR/dwsim.git |
| 2 | BioSTEAMDevelopmentGroup/biosteam | ⭐252 | Python | — | https://github.com/BioSTEAMDevelopmentGroup/biosteam.git |
| 3 | equinor/neqsim | ⭐115 | Java | Apache-2.0 | https://github.com/equinor/neqsim.git |
| 4 | Fortiphyd/GRFICSv3 | ⭐139 | — | — | https://github.com/Fortiphyd/GRFICSv3.git |
| 5 | kevingreenman/awesome-chemical-engineering-education | ⭐193 | — | — | https://github.com/kevingreenman/awesome-chemical-engineering-education.git |
| 6 | youmustfight/ai-teas | ⭐5 | Python | — | https://github.com/youmustfight/ai-teas.git |
| 7 | zwang1995/BayesCAMPD | ⭐0 | Python | — | https://github.com/zwang1995/BayesCAMPD.git |
| 8 | I-Optimization/MOGNN | ⭐3 | Python | — | https://github.com/I-Optimization/MOGNN.git |
| 9 | Talengi/phase | ⭐9 | Python | — | https://github.com/Talengi/phase.git |
| 10 | Pouria-MK (3 plant-design repos) | ⭐1-2 | — | — | https://github.com/Pouria-MK |

---

## NOT FOUND — REPLACEMENT STRATEGY

| Original | Replacement Approach |
|----------|---------------------|
| HASILT Platform | Build HAZOP/LOPA/SIL/SRS from IEC 61511 methodology + Python templates |
| InoSense | Design digital twin architecture from first principles (OSIsoft PI + ML) |
| OptiML PSE Lab | Use scikit-learn / PyTorch directly for process optimization |
| Process Safety Assessment | Implement HAZOP generation using structured LLM prompting |
| kesler20/expert_system | Manual ASME B31.3 / API 650 / GB standards checklist |
| kb / knowhub | Use ChromaDB (⭐17K) or LanceDB (⭐10K) for vector knowledge base |
| text-to-flowsheet | Build LLM-based flowsheet generator from process description |
| Plant-Design-and-Economics (Pouria-MK) | Use his 3 existing plant-design repos as DCF templates |

---

## VERDICT

**8 of 17 repos confirmed real and clonable. 9 need in-house implementation.**

This is actually good news — the core simulation engines (DWSIM + BioSTEAM + NeqSim) are all real and well-maintained. The safety, digital twin, and knowledge base components we'll build from scratch using proven methodologies and modern tools.

---

## NEXT: Clone all available repos

Terminal access is currently blocked. Once consent is granted, all 10 repos will be cloned into /root/chemicongroup-plant/repos/
