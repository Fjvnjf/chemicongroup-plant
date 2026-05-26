#!/usr/bin/env python3
"""
Chemicon Group — Process Safety Assessment Engine
==================================================
Implements IEC 61511 safety lifecycle: HAZOP → LOPA → SIL → SRS

Methodology: CCPS Guidelines for Hazard Evaluation Procedures, 3rd Ed.
             IEC 61511 — Functional Safety for Process Industry

Usage:
    python safety_engine.py --hazop        # Generate HAZOP worksheet
    python safety_engine.py --lopa         # Layer of Protection Analysis
    python safety_engine.py --sil          # SIL determination
    python safety_engine.py --all          # Full safety package
"""

import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional

# =============================================================================
# HAZOP — Hazard and Operability Study
# =============================================================================

# Standard HAZOP guide words with meanings
GUIDE_WORDS = {
    "NO / NOT": "Complete negation of design intent",
    "MORE": "Quantitative increase (flow, temp, pressure, level)",
    "LESS": "Quantitative decrease",
    "AS WELL AS": "Qualitative increase (impurities, side reactions)",
    "PART OF": "Qualitative decrease (missing component)",
    "REVERSE": "Logical opposite of design intent",
    "OTHER THAN": "Complete substitution (wrong material, wrong state)",
    "EARLY": "Timing — before intended",
    "LATE": "Timing — after intended",
    "BEFORE": "Sequence — step occurs too early in sequence",
    "AFTER": "Sequence — step occurs too late in sequence",
}

# Process parameters commonly analyzed
PARAMETERS = [
    "Flow",
    "Temperature",
    "Pressure",
    "Level",
    "Composition",
    "pH",
    "Reaction",
    "Phase",
    "Viscosity",
]

# Severity levels for risk matrix (semi-quantitative)
SEVERITY_LEVELS = {
    1: {"label": "Negligible", "desc": "Minor injury or no injury; <$10K damage"},
    2: {"label": "Minor", "desc": "Single injury, no lost time; $10K-$100K damage"},
    3: {"label": "Moderate", "desc": "Multiple injuries, lost time; $100K-$1M damage"},
    4: {"label": "Major", "desc": "Single fatality or permanent disability; $1M-$10M damage"},
    5: {"label": "Catastrophic", "desc": "Multiple fatalities; >$10M damage; offsite impact"},
}

LIKELIHOOD_LEVELS = {
    1: {"label": "Remote", "desc": "< 1 in 10,000 years"},
    2: {"label": "Unlikely", "desc": "1 in 1,000 to 1 in 10,000 years"},
    3: {"label": "Possible", "desc": "1 in 100 to 1 in 1,000 years"},
    4: {"label": "Likely", "desc": "1 in 10 to 1 in 100 years"},
    5: {"label": "Frequent", "desc": "> 1 in 10 years"},
}

# Risk matrix (severity × likelihood → risk level)
RISK_MATRIX = {
    (1,1): "L", (1,2): "L", (1,3): "L", (1,4): "L", (1,5): "M",
    (2,1): "L", (2,2): "L", (2,3): "M", (2,4): "M", (2,5): "M",
    (3,1): "L", (3,2): "M", (3,3): "M", (3,4): "H", (3,5): "H",
    (4,1): "M", (4,2): "M", (4,3): "H", (4,4): "H", (4,5): "E",
    (5,1): "M", (5,2): "H", (5,3): "H", (5,4): "E", (5,5): "E",
}
RISK_LABELS = {"L": "Low", "M": "Medium", "H": "High", "E": "Extreme"}

# Typical chemical plant nodes for HAZOP analysis
DEFAULT_NODES = [
    {
        "id": "N-001",
        "name": "Feedstock Receiving & Storage",
        "equipment": ["Storage tanks", "Unloading pumps", "Transfer lines"],
        "parameters": ["Flow", "Level", "Composition", "Temperature"],
        "intent": "Receive and store feedstock at ambient conditions",
    },
    {
        "id": "N-002",
        "name": "Feed Preparation & Pre-treatment",
        "equipment": ["Pre-treatment reactor", "Heat exchanger", "Feed pump"],
        "parameters": ["Flow", "Temperature", "Pressure", "Composition", "pH"],
        "intent": "Prepare feedstock to reaction specifications",
    },
    {
        "id": "N-003",
        "name": "Main Reactor Section",
        "equipment": ["Primary reactor", "Agitator", "Cooling jacket", "Catalyst feed"],
        "parameters": ["Temperature", "Pressure", "Flow", "Reaction", "Composition"],
        "intent": "Convert feedstock to product at specified yield and selectivity",
    },
    {
        "id": "N-004",
        "name": "Product Separation & Purification",
        "equipment": ["Distillation column", "Reboiler", "Condenser", "Extraction column"],
        "parameters": ["Temperature", "Pressure", "Flow", "Level", "Composition"],
        "intent": "Separate product to >99.5% purity",
    },
    {
        "id": "N-005",
        "name": "Product Storage & Loading",
        "equipment": ["Product storage tanks", "Loading pumps", "Transfer lines"],
        "parameters": ["Flow", "Level", "Temperature"],
        "intent": "Store and load finished product safely",
    },
    {
        "id": "N-006",
        "name": "Utility Systems",
        "equipment": ["Cooling tower", "Boiler", "Compressed air", "Nitrogen generation"],
        "parameters": ["Flow", "Temperature", "Pressure", "Level"],
        "intent": "Supply utilities to all process units",
    },
    {
        "id": "N-007",
        "name": "Effluent Treatment & Environmental",
        "equipment": ["Wastewater treatment", "Scrubber", "Flare system"],
        "parameters": ["Flow", "Composition", "pH", "Level"],
        "intent": "Treat all emissions to meet Chinese GB standards",
    },
]


# =============================================================================
# HAZOP Generator
# =============================================================================

class HAZOPGenerator:
    """Generates HAZOP worksheets for chemical process nodes."""
    
    def __init__(self, nodes: List[Dict] = None):
        self.nodes = nodes or DEFAULT_NODES
        self.worksheet: List[Dict] = []
        
    def generate_deviation_db(self) -> List[Dict]:
        """Build a deviation database with cause-consequence-safeguard triples."""
        db = []
        
        for node in self.nodes:
            for param in node.get("parameters", []):
                for gw_key, gw_desc in GUIDE_WORDS.items():
                    # Skip nonsensical combinations
                    if not self._valid_combination(param, gw_key, node["name"]):
                        continue
                    
                    deviation = f"{gw_key} {param}"
                    
                    entry = {
                        "node_id": node["id"],
                        "node": node["name"],
                        "parameter": param,
                        "guide_word": gw_key,
                        "deviation": deviation,
                        "intent": node["intent"],
                        "causes": self._get_causes(param, gw_key, node),
                        "consequences": self._get_consequences(param, gw_key, node),
                        "safeguards_existing": self._get_safeguards(param, gw_key, node),
                        "severity": self._estimate_severity(param, gw_key, node),
                        "likelihood": self._estimate_likelihood(param, gw_key, node),
                        "risk": "",
                        "recommendations": [],
                        "requires_sil": False,
                    }
                    
                    # Calculate risk
                    entry["risk"] = RISK_MATRIX.get(
                        (entry["severity"], entry["likelihood"]), "M"
                    )
                    
                    # Add recommendations for High/Extreme risks
                    if entry["risk"] in ("H", "E"):
                        entry["recommendations"] = self._get_recommendations(
                            param, gw_key, node
                        )
                        # SIL required for High+ risks with safety instrumented function
                        if self._needs_sif(param, gw_key, node):
                            entry["requires_sil"] = True
                    
                    db.append(entry)
        
        self.worksheet = db
        return db
    
    def _valid_combination(self, param: str, gw: str, node_name: str) -> bool:
        """Check if guide word + parameter combination makes sense."""
        # Skip physically impossible combinations
        impossible = [
            ("Temperature", "REVERSE"),  # Temperature can't reverse
            ("Pressure", "REVERSE"),     # Pressure can't reverse (vacuum is "LESS")
            ("Level", "AS WELL AS"),     # Level can't have extra material
        ]
        if (param, gw) in impossible:
            return False
        
        # Skip some trivial combinations to keep worksheet focused
        skip_combos = [
            ("Viscosity", "NO / NOT"),
            ("Phase", "EARLY"),
            ("Phase", "LATE"),
        ]
        if (param, gw) in skip_combos:
            return False
        
        return True
    
    def _get_causes(self, param: str, gw: str, node: Dict) -> List[str]:
        """Generate plausible causes for a deviation."""
        name = node["name"].lower()
        causes_map = {
            ("Flow", "NO / NOT"): ["Pump failure", "Valve inadvertently closed", "Line blockage", "Power failure"],
            ("Flow", "MORE"): ["Control valve failure open", "Pump overspeed", "Upstream pressure surge"],
            ("Flow", "LESS"): ["Partial blockage", "Pump wear", "Filter clogging", "Valve partially closed"],
            ("Flow", "REVERSE"): ["Check valve failure", "Downstream pressure higher than upstream", "Pump shutdown causing backflow"],
            ("Temperature", "MORE"): ["Cooling water failure", "Exothermic reaction runaway", "Heat exchanger fouling", "Steam control valve failure"],
            ("Temperature", "LESS"): ["Heating failure", "Excessive cooling", "Endothermic reaction", "Feed too cold"],
            ("Pressure", "MORE"): ["Blocked outlet", "Thermal expansion", "Gas generation", "Relief valve failure"],
            ("Pressure", "LESS"): ["Vacuum pump failure", "Leak to atmosphere", "Condensation", "Relief valve stuck open"],
            ("Level", "MORE"): ["Inlet valve stuck open", "Outlet blocked", "Level controller failure", "Operator error"],
            ("Level", "LESS"): ["Leak to containment", "Outlet valve stuck open", "Pump cavitation", "Level transmitter failure"],
            ("Reaction", "MORE"): ["Catalyst overdose", "Temperature runaway", "Feed rate too high"],
            ("Reaction", "LESS"): ["Catalyst poisoning", "Low temperature", "Inhibitor present", "Feed rate too low"],
            ("Composition", "OTHER THAN"): ["Wrong feedstock delivered", "Contamination", "Reagent degradation", "Mixing error"],
        }
        
        key = (param, gw)
        if key in causes_map:
            return causes_map[key]
        
        # Generic causes
        return [f"Equipment failure affecting {param}", f"Control system malfunction", f"Human error during operation"]
    
    def _get_consequences(self, param: str, gw: str, node: Dict) -> List[str]:
        name = node["name"].lower()
        
        if "reactor" in name:
            if param == "Temperature" and gw == "MORE":
                return ["Potential thermal runaway", "Catalyst deactivation", "Byproduct formation", "Equipment damage from overheating", "Possible vessel rupture and release"]
            if param == "Pressure" and gw == "MORE":
                return ["Vessel overpressure", "Gasket failure", "Potential rupture and toxic/flammable release", "Loss of containment"]
        
        if "storage" in name:
            if param == "Level" and gw == "MORE":
                return ["Tank overflow", "Spill to secondary containment", "Potential environmental release", "Product loss"]
            if param == "Level" and gw == "LESS":
                return ["Pump cavitation", "Process upset downstream", "Production interruption"]
        
        if "distillation" in name or "separation" in name:
            if param == "Temperature" and gw == "MORE":
                return ["Off-spec product", "Column flooding", "Thermal degradation of product", "Energy waste"]
        
        return ["Process upset", "Product quality deviation", "Potential equipment damage", "Production loss"]
    
    def _get_safeguards(self, param: str, gw: str, node: Dict) -> List[str]:
        """List existing safeguards (before recommendations)."""
        name = node["name"].lower()
        safeguards = []
        
        # Standard safeguards for chemical plants
        if "reactor" in name:
            safeguards = [
                "DCS temperature control loop with alarms",
                "Independent high-temperature alarm and trip",
                "Pressure relief valve (sized for runaway scenario)",
                "Rupture disk as secondary overpressure protection",
                "Reactor quench system (manual activation)",
                "Operator rounds — temperature trending review",
            ]
        elif "storage" in name:
            safeguards = [
                "High-level alarm (DCS)",
                "Independent high-high level switch",
                "Secondary containment / bund wall",
                "Level gauge with local indication",
                "Overflow line to safe location",
                "Regular tank inspection program",
            ]
        elif "distillation" in name:
            safeguards = [
                "Column pressure control loop",
                "High column differential pressure alarm",
                "Reflux failure alarm",
                "Bottom level control with low-low alarm",
                "Pressure relief valve on column",
                "Operator training on column upset response",
            ]
        else:
            safeguards = [
                "Process alarms in DCS",
                "Operator rounds",
                "Standard operating procedures",
                "Preventive maintenance program",
            ]
        
        return safeguards
    
    def _estimate_severity(self, param: str, gw: str, node: Dict) -> int:
        """Estimate severity if safeguard fails."""
        name = node["name"].lower()
        
        if "reactor" in name:
            if param in ("Temperature", "Pressure") and gw in ("MORE",):
                return 5  # Catastrophic — potential for runaway and release
            if param in ("Reaction",) and gw in ("MORE", "OTHER THAN"):
                return 5
            return 3
        
        if "storage" in name:
            if param == "Level" and gw == "MORE":
                return 3  # Environmental release
            return 2
        
        if "distillation" in name:
            return 2
        
        return 2
    
    def _estimate_likelihood(self, param: str, gw: str, node: Dict) -> int:
        """Estimate likelihood without safeguards."""
        name = node["name"].lower()
        
        if "reactor" in name:
            if param == "Temperature" and gw == "MORE":
                return 3  # Possible — cooling failure is a known scenario
            return 2
        
        if param == "Flow" and gw in ("NO / NOT", "LESS"):
            return 3  # Pump failures are common
        
        return 2
    
    def _get_recommendations(self, param: str, gw: str, node: Dict) -> List[str]:
        recommendations = []
        
        if param in ("Temperature", "Pressure") and gw == "MORE":
            recommendations = [
                "Install SIL-rated independent shutdown system",
                "Add redundant temperature/pressure transmitters (2oo3 voting)",
                "Implement automated emergency quench/depressurization",
                "Install additional rupture disk for common-mode failure protection",
                "Conduct HAZOP revalidation after detailed design",
                "Add real-time consequence modeling for operator guidance",
            ]
        elif param == "Level" and gw == "MORE":
            recommendations = [
                "Install independent high-high level trip (SIL-1 or SIL-2)",
                "Add radar + displacer level for diverse measurement",
                "Automate inlet valve closure on high-high level",
                "Review overflow line sizing for worst-case inlet flow",
            ]
        
        return recommendations
    
    def _needs_sif(self, param: str, gw: str, node: Dict) -> bool:
        """Determine if a Safety Instrumented Function (SIF) is needed."""
        if param in ("Temperature", "Pressure") and gw == "MORE":
            return True
        if param == "Level" and gw == "MORE":
            return True
        return False
    
    def print_hazop_table(self, max_rows: int = 50):
        """Print formatted HAZOP worksheet."""
        if not self.worksheet:
            self.generate_deviation_db()
        
        print("=" * 120)
        print("  HAZOP WORKSHEET — Chemicon Group China Plant")
        print(f"  Generated: {datetime.now().strftime('%Y-%m-%d')}")
        print("  Methodology: IEC 61882 / CCPS Guidelines")
        print("=" * 120)
        
        count = 0
        for entry in self.worksheet:
            if count >= max_rows:
                print(f"\n  ... ({len(self.worksheet) - max_rows} more rows — run with full export)")
                break
            
            risk_flag = {"L": "🟢", "M": "🟡", "H": "🟠", "E": "🔴"}.get(entry["risk"], "⚪")
            sil_flag = " [SIL REQUIRED]" if entry["requires_sil"] else ""
            
            print(f"\n  ── {entry['node_id']}: {entry['node']} ──")
            print(f"  {risk_flag} Deviation: {entry['deviation']} | Risk: {RISK_LABELS[entry['risk']]}{sil_flag}")
            print(f"  Intent: {entry['intent']}")
            print(f"  Causes:")
            for c in entry["causes"]:
                print(f"    • {c}")
            print(f"  Consequences:")
            for c in entry["consequences"]:
                print(f"    • {c}")
            print(f"  Existing Safeguards:")
            for s in entry["safeguards_existing"]:
                print(f"    ✓ {s}")
            if entry["recommendations"]:
                print(f"  Recommendations:")
                for r in entry["recommendations"]:
                    print(f"    → {r}")
            
            count += 1
    
    def export_to_json(self, filepath: str):
        if not self.worksheet:
            self.generate_deviation_db()
        with open(filepath, 'w') as f:
            json.dump(self.worksheet, f, indent=2, ensure_ascii=False)
        print(f"✅ HAZOP worksheet exported to {filepath} ({len(self.worksheet)} rows)")
    
    def stats(self) -> Dict:
        if not self.worksheet:
            self.generate_deviation_db()
        risk_counts = {"L": 0, "M": 0, "H": 0, "E": 0}
        sil_count = 0
        for entry in self.worksheet:
            risk_counts[entry["risk"]] = risk_counts.get(entry["risk"], 0) + 1
            if entry["requires_sil"]:
                sil_count += 1
        return {
            "total_deviations": len(self.worksheet),
            "risk_distribution": {RISK_LABELS[k]: v for k, v in risk_counts.items()},
            "sil_required_count": sil_count,
            "nodes_analyzed": len(self.nodes),
        }


# =============================================================================
# LOPA — Layer of Protection Analysis
# =============================================================================

class LOPAAnalyzer:
    """Simplified Layer of Protection Analysis for top HAZOP scenarios."""
    
    # Typical IPL (Independent Protection Layer) PFD values
    IPL_PFD = {
        "BPCS control loop": 0.1,
        "Operator response (10+ min)": 0.1,
        "Operator response (40+ min)": 0.01,
        "Safety instrumented function (SIL-1)": 0.1,
        "Safety instrumented function (SIL-2)": 0.01,
        "Safety instrumented function (SIL-3)": 0.001,
        "Pressure relief valve": 0.01,
        "Rupture disk": 0.01,
        "Bund / secondary containment": 0.01,
        "Flame arrestor": 0.01,
        "Check valve": 0.1,
        "Emergency shutdown valve": 0.01,
    }
    
    # Target mitigated event likelihood by severity
    TARGET_MEL = {
        1: 1e-2,   # 10⁻² per year
        2: 1e-3,   # 10⁻³ per year
        3: 1e-4,   # 10⁻⁴ per year
        4: 1e-5,   # 10⁻⁵ per year
        5: 1e-6,   # 10⁻⁶ per year
    }
    
    def __init__(self, hazop_worksheet: List[Dict]):
        self.worksheet = hazop_worksheet
        self.results = []
    
    def analyze_top_scenarios(self, limit: int = 10):
        """Run LOPA on the highest-risk HAZOP deviations."""
        # Filter High and Extreme risk scenarios
        top = [e for e in self.worksheet if e["risk"] in ("H", "E")]
        top = sorted(top, key=lambda e: (e["severity"], e["likelihood"]), reverse=True)[:limit]
        
        for entry in top:
            # Initiating event frequency (based on likelihood)
            ie_freq_map = {1: 1e-4, 2: 1e-3, 3: 1e-2, 4: 1e-1, 5: 1.0}
            ie_freq = ie_freq_map.get(entry["likelihood"], 1e-2)
            
            # Identify IPLs from existing safeguards
            ipls = self._identify_ipls(entry)
            
            # Calculate mitigated event likelihood
            mel = ie_freq
            for ipl_name, pfd in ipls:
                mel *= pfd
            
            # Target MEL
            target_mel = self.TARGET_MEL.get(entry["severity"], 1e-4)
            
            # SIL gap calculation
            gap = mel / target_mel if target_mel > 0 else float('inf')
            sil_needed = 0
            if gap > 1:
                # Calculate required risk reduction
                rrf_needed = gap
                if rrf_needed <= 10:
                    sil_needed = 1
                elif rrf_needed <= 100:
                    sil_needed = 2
                elif rrf_needed <= 1000:
                    sil_needed = 3
                else:
                    sil_needed = 4
            
            result = {
                "node": entry["node"],
                "deviation": entry["deviation"],
                "severity": entry["severity"],
                "ie_frequency": ie_freq,
                "ipls": [{"name": n, "pfd": p} for n, p in ipls],
                "mel": mel,
                "target_mel": target_mel,
                "gap_factor": round(gap, 2),
                "sil_required": sil_needed if sil_needed > 0 else None,
                "acceptable": mel <= target_mel,
            }
            self.results.append(result)
        
        return self.results
    
    def _identify_ipls(self, entry: Dict) -> List[tuple]:
        """Map HAZOP safeguards to IPL categories with PFD values."""
        ipls = []
        for safeguard in entry.get("safeguards_existing", []):
            sl = safeguard.lower()
            for ipl_name, pfd in self.IPL_PFD.items():
                if ipl_name.lower() in sl:
                    ipls.append((ipl_name, pfd))
                    break
            else:
                # Generic mapping
                if "alarm" in sl:
                    ipls.append(("BPCS control loop", 0.1))
                elif "relief" in sl or "rupture" in sl:
                    ipls.append(("Pressure relief valve", 0.01))
                elif "containment" in sl or "bund" in sl:
                    ipls.append(("Bund / secondary containment", 0.01))
                elif "operator" in sl:
                    ipls.append(("Operator response (10+ min)", 0.1))
        
        return ipls
    
    def print_lopa_report(self):
        if not self.results:
            self.analyze_top_scenarios()
        
        print("\n" + "=" * 100)
        print("  LAYER OF PROTECTION ANALYSIS (LOPA)")
        print(f"  Chemicon Group China Plant")
        print("=" * 100)
        
        for i, r in enumerate(self.results, 1):
            status = "✅ ACCEPTABLE" if r["acceptable"] else "❌ GAP — Action Required"
            sil_info = f"SIL-{r['sil_required']}" if r["sil_required"] else "None"
            
            print(f"\n  Scenario {i}: {r['node']} — {r['deviation']}")
            print(f"  Severity: {r['severity']} | IE Frequency: {r['ie_frequency']:.2e}/yr")
            print(f"  IPLs identified:")
            for ipl in r["ipls"]:
                print(f"    • {ipl['name']} (PFD = {ipl['pfd']})")
            print(f"  Mitigated Event Likelihood: {r['mel']:.2e}/yr")
            print(f"  Target MEL: {r['target_mel']:.2e}/yr")
            print(f"  Gap Factor: {r['gap_factor']}x")
            print(f"  SIL Required: {sil_info}")
            print(f"  Status: {status}")


# =============================================================================
# SIL Determination
# =============================================================================

class SILDetermination:
    """Safety Integrity Level determination per IEC 61511."""
    
    def __init__(self, lopa_results: List[Dict]):
        self.lopa_results = lopa_results
    
    def generate_srs_draft(self, scenario_idx: int = 0) -> str:
        """Generate a draft Safety Requirements Specification for a SIF."""
        if not self.lopa_results:
            return "No LOPA results available."
        
        if scenario_idx >= len(self.lopa_results):
            scenario_idx = 0
        
        r = self.lopa_results[scenario_idx]
        if not r["sil_required"]:
            return f"No SIL required for scenario: {r['deviation']}"
        
        srs = f"""
SAFETY REQUIREMENTS SPECIFICATION (SRS) — DRAFT
=================================================
Document ID: SRS-{scenario_idx+1:03d}
Project: Chemicon Group China Plant
Date: {datetime.now().strftime('%Y-%m-%d')}
Standard: IEC 61511

SIF ID: SIF-{scenario_idx+1:03d}
SIF Description: Emergency shutdown on {r['deviation'].lower()}
Process Node: {r['node']}

1. SAFETY FUNCTION
   Upon detection of {r['deviation'].lower()} condition, the SIF shall
   automatically initiate shutdown of the affected process unit within
   the required process safety time.

2. SIL REQUIREMENT
   Target SIL: SIL-{r['sil_required']}
   Required Risk Reduction Factor (RRF): {'>' + str(int(r['gap_factor']))}
   Demand Mode: Low demand (≤ 1 demand per year)

3. SENSOR SUBSYSTEM
   - Architecture: 2oo3 (2 out of 3 voting)
   - Sensor type: Smart transmitter with diagnostics
   - Trip setting: To be determined during detailed design
   - Proof test interval: 12 months (TBD based on PFD calculation)

4. LOGIC SOLVER
   - Architecture: 1oo1D (SIL {r['sil_required']} certified safety PLC)
   - Response time: < 500 ms from trip condition to output
   - Diagnostics: Continuous self-testing with fault annunciation
   - Bypass management: Strict MOC procedure with time-limited bypass

5. FINAL ELEMENT SUBSYSTEM
   - Architecture: 1oo2 (1 out of 2) shutdown valves
   - Valve type: Fail-safe (spring-return) ball/butterfly valve
   - Stroke time: < 2 seconds to fully closed
   - Partial stroke testing: Online PST capability, quarterly

6. SUPPORT SYSTEMS
   - Power: UPS-backed, 30-minute autonomy
   - Pneumatic: Dedicated instrument air receiver
   - Communications: Hardwired (4-20mA + digital)

7. PROOF TESTING
   - Full proof test interval: Per PFD calculation (initial: 12 months)
   - Test coverage: >95%
   - Documentation: Test records maintained per IEC 61511

8. BYPASS MANAGEMENT
   - Maximum bypass duration: 8 hours
   - Approval: Operations Manager + Safety Engineer
   - Compensating measures: Continuous operator monitoring required

9. ALARMS & HUMAN INTERFACE
   - Pre-trip alarm in DCS at 90% of trip point
   - SIF status indication on operator HMI
   - Bypass status prominently displayed
   - Automatic event logging in safety historian

10. VERIFICATION & VALIDATION
    - FAT (Factory Acceptance Test) required
    - SAT (Site Acceptance Test) with full functional test
    - Initial validation before first hazardous material introduction
    - Periodic functional assessment (annual)

========================================================================
THIS IS A DRAFT SRS — REQUIRES DETAILED ENGINEERING INPUT
"""
        return srs


# =============================================================================
# CHINESE STANDARDS CHECKLIST
# =============================================================================

CHINESE_GB_STANDARDS = {
    "Pressure Vessels": [
        "GB 150 — Pressure Vessels",
        "TSG 21-2016 — Supervision Regulation on Safety Technology for Stationary Pressure Vessel",
    ],
    "Piping": [
        "GB/T 20801 — Pressure Piping Code",
        "TSG D0001 — Pressure Pipe Safety Technical Supervision Regulation",
    ],
    "Fire Protection": [
        "GB 50160 — Fire Prevention Code for Petrochemical Enterprises",
        "GB 50016 — Code for Fire Protection Design of Buildings",
    ],
    "Emission & Environment": [
        "GB 31571 — Emission Standard for Petrochemical Industry",
        "GB 8978 — Integrated Wastewater Discharge Standard",
        "GB 16297 — Comprehensive Emission Standard for Air Pollutants",
    ],
    "Safety Management": [
        "AQ/T 3034 — Guidelines for Chemical Process Safety Management",
        "GB 18218 — Identification of Major Hazard Installations",
        "GB 30871 — Safety Code for Special Work in Chemical Enterprises",
    ],
    "Electrical & Instrumentation": [
        "GB 50058 — Code for Design of Electrical Installations in Explosive Atmospheres",
        "GB/T 50770 — Code for Design of Safety Instrumented Systems in Petrochemical Industry",
    ],
}

# ASME/API equivalents for reference
INTERNATIONAL_STANDARDS = {
    "Pressure Vessels": ["ASME BPVC Section VIII", "API 510"],
    "Piping": ["ASME B31.3", "API 570"],
    "Tanks": ["API 650", "API 620"],
    "Relief Systems": ["API 520", "API 521"],
    "Fire Protection": ["NFPA 30", "API 2001"],
    "Rotating Equipment": ["API 610", "API 682"],
    "Safety Instrumentation": ["IEC 61511", "ISA 84"],
}


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Process Safety Engine")
    parser.add_argument("--hazop", action="store_true", help="Generate HAZOP worksheet")
    parser.add_argument("--lopa", action="store_true", help="Run LOPA analysis")
    parser.add_argument("--sil", action="store_true", help="Generate SIL / SRS")
    parser.add_argument("--all", action="store_true", help="Full safety package")
    parser.add_argument("--export", help="Export HAZOP to JSON")
    args = parser.parse_args()
    
    if not any([args.hazop, args.lopa, args.sil, args.all]):
        args.all = True
    
    print("\n" + "█" * 80)
    print("  CHEMICON GROUP — PROCESS SAFETY ASSESSMENT")
    print("  China Chemical Plant Project")
    print("█" * 80)
    
    # HAZOP
    if args.hazop or args.all:
        hazop = HAZOPGenerator()
        hazop.generate_deviation_db()
        hazop.print_hazop_table(max_rows=30)
        stats = hazop.stats()
        print(f"\n  📊 HAZOP Statistics:")
        print(f"     Total deviations analyzed: {stats['total_deviations']}")
        print(f"     Risk distribution:")
        for risk, count in stats["risk_distribution"].items():
            bar = "█" * count
            print(f"       {risk}: {bar} ({count})")
        print(f"     Scenarios requiring SIL: {stats['sil_required_count']}")
        
        if args.export:
            hazop.export_to_json(args.export)
    
    # LOPA
    if (args.lopa or args.all) and 'hazop' in dir():
        lopa = LOPAAnalyzer(hazop.worksheet)
        lopa.analyze_top_scenarios(limit=8)
        lopa.print_lopa_report()
    elif args.lopa or args.all:
        hazop = HAZOPGenerator()
        hazop.generate_deviation_db()
        lopa = LOPAAnalyzer(hazop.worksheet)
        lopa.analyze_top_scenarios(limit=8)
        lopa.print_lopa_report()
    
    # SIL / SRS
    if args.sil or args.all:
        sil = SILDetermination(lopa.results)
        srs = sil.generate_srs_draft(scenario_idx=0)
        print(srs)
    
    # Standards checklist
    if args.all:
        print("\n" + "=" * 80)
        print("  APPLICABLE STANDARDS & CODES")
        print("=" * 80)
        print("\n  🇨🇳 Chinese GB Standards:")
        for category, standards in CHINESE_GB_STANDARDS.items():
            print(f"\n    {category}:")
            for s in standards:
                print(f"      • {s}")
        
        print("\n  🌐 International Standards (ASME/API/IEC):")
        for category, standards in INTERNATIONAL_STANDARDS.items():
            print(f"\n    {category}:")
            for s in standards:
                print(f"      • {s}")
    
    print("\n" + "█" * 80)
    print("  SAFETY PACKAGE COMPLETE")
    print("█" * 80)
