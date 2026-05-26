# In-House Builds — Components We Build From Scratch
## Status: DESIGN PHASE

Since 9 of the 17 named repos don't exist publicly, we build these ourselves
using proven methodologies and modern open-source tools.

---

## 1. HASILT Replacement — Safety Lifecycle Engine
**What it does:** HAZOP → LOPA → SIL Determination → SRS
**Our approach:** Python module implementing IEC 61511 methodology
- hailt_hazop.py — Guide word engine, deviation matrix, risk matrix
- hailt_lopa.py — Layer of protection analysis with IPL database
- hailt_sil.py — SIL determination (risk graph + LOPA methods)
- hailt_srs.py — Safety Requirements Specification template generator
**Reference:** IEC 61511, CCPS Guidelines

## 2. InoSense Replacement — Digital Twin Blueprint
**What it does:** 4D digital twin architecture with AI/ML monitoring
**Our approach:** Architecture document + data flow diagrams
- Data sources: DCS, historians (OSIsoft PI), vibration, thermography
- ML modules: anomaly detection, predictive maintenance, soft sensors
- Visualization: 3D model integration, real-time dashboards

## 3. Text-to-Flowsheet Replacement
**What it does:** Parse NL process description into flowsheet JSON
**Our approach:** LLM prompt chain → DWSIM-compatible flowsheet specification
- Input: natural language process description
- Output: unit operations list, stream connections, initial conditions

## 4. Process Safety Assessment Replacement
**What it does:** Generate HAZOP tables, fault trees, event trees
**Our approach:** Structured templates + LLM-aided completion
- HAZOP template with guide words, parameters, deviations
- Fault tree builder for top events
- Bowtie diagram generator

## 5. Knowledge Base (kb/knowhub)
**What it does:** Vector-indexed document QA
**Our approach:** ChromaDB + sentence-transformers
- chromadb_for_chemicon.py — ingest pipeline
- query_agent.py — natural language queries over all reports

## 6. OptiML PSE Lab Replacement
**What it does:** ML for process parameter optimization
**Our approach:** scikit-learn + optuna + PyTorch
- Surrogate model training on DWSIM simulation data
- Bayesian optimization for operating conditions
- Distillation column energy optimization

---

## TOOLS WE'LL USE (pip install once terminal works)

```
chromadb          # Vector DB for knowledge base
sentence-transformers  # Embeddings
scikit-learn      # ML models
optuna            # Hyperparameter optimization
pandas, numpy     # Data processing
matplotlib        # Visualization
pyyaml            # Config files
```
