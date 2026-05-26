# Digital Twin & Cybersecurity Architecture
## Chemicon Group — China Chemical Plant
### Based on: InoSense blueprint + GRFICSv3 + Purdue Model

---

## 1. 4D DIGITAL TWIN CONCEPT

### What is a 4D Digital Twin?
A 4D digital twin adds TIME as the 4th dimension to the traditional 3D model:
- **3D**: Physical asset geometry, layout, piping, equipment
- **4D**: Real-time operational data overlaid on the 3D model over time

### Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    VISUALIZATION LAYER                       │
│  Web Dashboard │ Mobile App │ AR/VR │ 3D Walkthrough       │
├─────────────────────────────────────────────────────────────┤
│                    ANALYTICS LAYER                           │
│  Anomaly Detection │ Predictive Maintenance │ Soft Sensors  │
│  Process Optimization │ Energy Management │ Yield Prediction│
├─────────────────────────────────────────────────────────────┤
│                    DATA LAYER                                │
│  Real-time Historian │ Data Lake │ ML Feature Store        │
│  OSIsoft PI / InfluxDB │ Apache Kafka │ TimescaleDB        │
├─────────────────────────────────────────────────────────────┤
│                    INTEGRATION LAYER                         │
│  OPC-UA │ MQTT │ Modbus TCP │ HART │ Ethernet/IP │ Profinet│
├─────────────────────────────────────────────────────────────┤
│                    PHYSICAL LAYER                            │
│  DCS │ PLCs │ Sensors │ Actuators │ Smart Instruments      │
│  Vibration │ Thermography │ Corrosion │ Flow │ Level        │
└─────────────────────────────────────────────────────────────┘
```

### Data Sources (per process area)

| Area | Sensors | Frequency | Purpose |
|------|---------|-----------|---------|
| Fermentation | Temp, pH, DO, agitator RPM, off-gas CO2 | 1 sec | Real-time bioreactor monitoring |
| Separation | Column DP, reflux flow, temps, pressure | 1 sec | Distillation optimization |
| Crystallization | Temp ramp, supersaturation, particle size | 5 sec | Crystal size control |
| Utilities | Steam flow, cooling water ΔT, power | 10 sec | Energy efficiency |
| Rotating Equipment | Vibration (3-axis), bearing temp, current | 1 min | Predictive maintenance |

### AI/ML Monitoring Modules

1. **Anomaly Detection Engine**
   - Algorithm: Isolation Forest + LSTM autoencoder
   - Inputs: All sensor streams
   - Output: Anomaly score (0-100), root cause hypothesis
   - Alert threshold: >85 score triggers operator notification

2. **Predictive Maintenance**
   - Equipment: Pumps, compressors, agitators, centrifuges
   - Data: Vibration spectra, temperature trends, run hours
   - Model: XGBoost regression for RUL (Remaining Useful Life)
   - Output: "Replace bearing in 14 days (85% confidence)"

3. **Soft Sensors (Virtual Instruments)**
   - Replace expensive/offline analyzers with ML models
   - Example: Product purity soft sensor from column temperature profile
   - Model: PLS regression / neural network
   - Update frequency: Real-time (every measurement cycle)

4. **Energy Optimization**
   - Pinch analysis + real-time utility pricing
   - Heat exchanger network optimization
   - Steam balance optimization

5. **Yield Prediction**
   - Fermentation batch yield forecasting
   - Feedstock quality → product yield correlation
   - Model: Gradient boosting on historical batch data


## 2. OT/ICS NETWORK ARCHITECTURE (Purdue Model)

```
═══════════════════════════════════════════════════════════════
                    PURDUE ENTERPRISE REFERENCE ARCHITECTURE
═══════════════════════════════════════════════════════════════

LEVEL 5 — ENTERPRISE NETWORK
┌──────────────────────────────────────────────────────────┐
│  ERP (SAP/Oracle) │ Cloud Analytics │ Corporate WAN      │
│  Business Intelligence │ Email │ File Servers           │
└────────────────────┬─────────────────────────────────────┘
                     │ FIREWALL (DMZ)
                     │
LEVEL 4 — SITE BUSINESS PLANNING & LOGISTICS
┌──────────────────────────────────────────────────────────┐
│  MES (Manufacturing Execution System)                    │
│  Historian (OSIsoft PI) │ LIMS │ Planning/Scheduling    │
│  Engineering Workstation │ Asset Management             │
└────────────────────┬─────────────────────────────────────┘
                     │ FIREWALL (Industrial DMZ)
                     │ Jump Server (Bastion Host)
                     │
LEVEL 3 — SITE OPERATIONS & CONTROL
┌──────────────────────────────────────────────────────────┐
│  DCS Operator Stations (HMI)                             │
│  Engineering Stations │ Alarm Management                │
│  Data Historian (local buffer) │ OPC-UA Server          │
│  Digital Twin Server │ ML Inference Server             │
└────────────────────┬─────────────────────────────────────┘
                     │ FIREWALL (Control Perimeter)
                     │
LEVEL 2 — AREA SUPERVISORY CONTROL
┌──────────────────────────────────────────────────────────┐
│  Area Controllers │ RTUs │ HMIs (local panels)          │
│  Safety PLC (SIS) │ Fire & Gas System                   │
│  Redundant controllers for critical loops               │
└────────────────────┬─────────────────────────────────────┘
                     │
LEVEL 1 — BASIC CONTROL
┌──────────────────────────────────────────────────────────┐
│  PLCs │ Single-Loop Controllers │ Safety Relays          │
│  VFDs (Variable Frequency Drives)                        │
│  Motor Control Centers (MCC)                             │
└────────────────────┬─────────────────────────────────────┘
                     │
LEVEL 0 — PHYSICAL PROCESS
┌──────────────────────────────────────────────────────────┐
│  Sensors │ Actuators │ Transmitters │ Switchgear         │
│  Temp │ Pressure │ Flow │ Level │ pH │ Vibration         │
│  Valves │ Pumps │ Agitators │ Heat Exchangers           │
└──────────────────────────────────────────────────────────┘
```

### Network Segmentation Rules

| Segment | Subnet | Allowed Communication | Security Controls |
|---------|--------|----------------------|-------------------|
| Enterprise (L4-5) | 10.0.0.0/16 | Internet, email, cloud | Next-gen firewall, IDS/IPS |
| DMZ | 192.168.1.0/24 | Historian mirror, jump server | Application-layer firewall |
| Control (L3) | 192.168.10.0/24 | → DMZ only (initiated from L3) | Unidirectional gateway |
| Supervisory (L2) | 192.168.20.0/24 | ← L3 queries only | Protocol whitelist |
| Basic Control (L1) | 192.168.30.0/24 | ← L2 commands only | Deep packet inspection |
| Process (L0) | N/A (4-20mA, HART) | Physical only | Signal isolation |

### Cybersecurity Measures

1. **Network Segmentation**
   - Physical air-gap between L3 and above (data diode for historian)
   - VLAN segmentation within each level
   - No wireless on L0-L2

2. **Access Control**
   - Multi-factor authentication for all remote access
   - Jump server with session recording
   - Role-based access control (RBAC)
   - No direct internet access from L0-L3

3. **Endpoint Security**
   - Application whitelisting on all HMIs/engineering stations
   - USB port disabling on control systems
   - Antivirus with ICS-specific exclusions
   - Regular patch management (per IEC 62443)

4. **Monitoring & Detection**
   - Network intrusion detection (ICS-aware signatures)
   - Anomaly detection on process data (cyber + process anomalies)
   - SIEM integration with SOC
   - 24/7 monitoring with incident response plan

5. **Backup & Recovery**
   - Daily automated backup of all controllers/PLCs
   - Offline backup stored in fireproof safe
   - Quarterly disaster recovery drill
   - Spare hardware for critical components


## 3. DIGITAL TWIN IMPLEMENTATION ROADMAP

| Phase | Timeline | Deliverables |
|-------|----------|--------------|
| Phase 1 — Foundation | Months 1-6 | DCS/PLC data collection, historian setup, 3D plant model |
| Phase 2 — Visualization | Months 7-12 | Real-time dashboards, 3D walkthrough with live data overlay |
| Phase 3 — Analytics | Months 13-18 | Anomaly detection, predictive maintenance, soft sensors |
| Phase 4 — Optimization | Months 19-24 | Closed-loop optimization, energy management, autonomous operations |
| Phase 5 — Enterprise | Months 25+ | Supply chain integration, full digital thread, AR/VR training |


## 4. KEY PERFORMANCE INDICATORS (KPIs)

| KPI | Target | Measurement |
|-----|--------|-------------|
| Overall Equipment Effectiveness (OEE) | >85% | Availability × Performance × Quality |
| Predictive maintenance accuracy | >80% | Correct predictions / total alerts |
| Energy intensity | <baseline -15% | GJ/ton product |
| Unplanned downtime | <2% | Hours downtime / total hours |
| Safety instrumented function availability | >99.9% | SIL verification testing |
| Digital twin data latency | <5 seconds | Sensor to dashboard |

---

*Document ID: DT-001 | Version 1.0 | May 2026*
*Reference: IEC 62443, IEC 61511, NIST SP 800-82, GRFICSv3*
