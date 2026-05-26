#!/usr/bin/env python3
"""
Chemicon Group — China Chemical Plant DCF Model
================================================
Full 15-year discounted cash flow model with CAPEX, OPEX, NPV, IRR, payback period.
Parameterized — plug in plant specs when available.

Reference: Pouria-MK plant design & economics methodology
           Peters, Timmerhaus & West — Plant Design and Economics for Chemical Engineers

Usage:
    python dcf_model.py                    # Run with defaults
    python dcf_model.py --config my_plant.json  # Run with custom config
"""

import numpy as np
import pandas as pd
import json
import os
import sys
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple
import argparse
from numpy_financial import irr as np_irr

# =============================================================================
# CONFIGURATION — EDIT THESE VALUES WHEN PLANT SPECS ARRIVE
# =============================================================================

@dataclass
class PlantConfig:
    """Plant configuration — all values are placeholders until specs arrive."""
    
    # === PLANT IDENTITY ===
    project_name: str = "Chemicon China Chemical Plant"
    product: str = "TBD — bio-based succinic acid"
    location: str = "Jiangsu Province, China"
    capacity_tpy: float = 100_000  # tons per year
    operating_hours_per_year: float = 8000  # 91% uptime
    
    # === CAPEX (USD) ===
    # Equipment costs (delivered)
    equipment_reactors: float = 8_500_000
    equipment_distillation: float = 12_000_000
    equipment_heat_exchangers: float = 4_200_000
    equipment_pumps_compressors: float = 3_800_000
    equipment_tanks_vessels: float = 5_500_000
    equipment_instruments_controls: float = 2_500_000
    equipment_piping: float = 6_000_000
    equipment_electrical: float = 3_000_000
    
    @property
    def total_equipment_cost(self) -> float:
        return (self.equipment_reactors + self.equipment_distillation +
                self.equipment_heat_exchangers + self.equipment_pumps_compressors +
                self.equipment_tanks_vessels + self.equipment_instruments_controls +
                self.equipment_piping + self.equipment_electrical)
    
    # Installation factors (multipliers on equipment cost)
    installation_factor: float = 0.47      # 47% of equipment
    instrumentation_controls_factor: float = 0.18
    piping_factor: float = 0.30
    electrical_factor: float = 0.11
    buildings_factor: float = 0.18
    yard_improvements_factor: float = 0.10
    service_facilities_factor: float = 0.40
    land_factor: float = 0.06
    
    # Indirect costs
    engineering_supervision_factor: float = 0.33
    construction_expense_factor: float = 0.41
    contractor_fee_factor: float = 0.05
    contingency_factor: float = 0.15      # 15% contingency
    
    # Working capital
    working_capital_pct_opex: float = 0.15  # 15% of annual OPEX
    
    # === OPEX (USD/year) ===
    feedstock_cost_per_ton: float = 350     # $/ton feedstock
    feedstock_ratio: float = 1.8            # tons feedstock per ton product
    utility_cost_per_year: float = 6_500_000
    labor_cost_per_year: float = 2_800_000  # Operators + supervisors
    maintenance_pct_capex: float = 0.04     # 4% of fixed capital
    overhead_pct_labor_maintenance: float = 0.60  # 60% of (labor + maintenance)
    admin_pct_labor: float = 0.15           # 15% of labor
    r_and_d_pct_revenue: float = 0.02       # 2% of revenue
    insurance_pct_capex: float = 0.01       # 1% of fixed capital
    taxes_property_pct_capex: float = 0.02  # 2%
    
    # === REVENUE ===
    product_price_per_ton: float = 2_200    # $/ton target selling price
    byproduct_revenue_per_year: float = 1_200_000
    
    # === FINANCIAL ===
    tax_rate: float = 0.25                  # 25% Chinese corporate tax
    discount_rate: float = 0.12             # 12% WACC for chemical industry
    depreciation_years: int = 10            # Straight-line depreciation
    salvage_value_pct: float = 0.10         # 10% of fixed capital
    project_life_years: int = 15
    construction_years: int = 2
    construction_spend_profile: List[float] = field(default_factory=lambda: [0.40, 0.60])  # 40% year 1, 60% year 2
    
    # === CHINA-SPECIFIC ===
    china_vat_rate: float = 0.13
    china_income_tax_holiday_years: int = 2  # 2-year tax holiday for high-tech
    china_income_tax_half_years: int = 3     # 3 years at 12.5%


# =============================================================================
# FINANCIAL MODEL
# =============================================================================

class DCFModel:
    """Full DCF model for chemical plant investment analysis."""
    
    def __init__(self, config: PlantConfig):
        self.cfg = config
        self.results: Dict = {}
        
    def calculate_capex(self) -> Dict[str, float]:
        """Calculate total capital expenditure using factorial method."""
        tec = self.cfg.total_equipment_cost
        
        # Direct costs
        direct = {
            "Equipment (delivered)": tec,
            "Installation": tec * self.cfg.installation_factor,
            "Instrumentation & Controls": tec * self.cfg.instrumentation_controls_factor,
            "Piping": tec * self.cfg.piping_factor,
            "Electrical": tec * self.cfg.electrical_factor,
            "Buildings": tec * self.cfg.buildings_factor,
            "Yard Improvements": tec * self.cfg.yard_improvements_factor,
            "Service Facilities": tec * self.cfg.service_facilities_factor,
            "Land": tec * self.cfg.land_factor,
        }
        total_direct = sum(direct.values())
        
        # Indirect costs
        indirect = {
            "Engineering & Supervision": tec * self.cfg.engineering_supervision_factor,
            "Construction Expense": tec * self.cfg.construction_expense_factor,
            "Contractor Fee": tec * self.cfg.contractor_fee_factor,
            "Contingency": (total_direct + tec * 
                (self.cfg.engineering_supervision_factor + self.cfg.construction_expense_factor + 
                 self.cfg.contractor_fee_factor)) * self.cfg.contingency_factor,
        }
        total_indirect = sum(indirect.values())
        
        fixed_capital = total_direct + total_indirect
        
        return {
            "direct_costs": direct,
            "total_direct": total_direct,
            "indirect_costs": indirect,
            "total_indirect": total_indirect,
            "fixed_capital_investment": fixed_capital,
            "working_capital": 0,  # Calculated after OPEX
            "total_capital_investment": fixed_capital,  # + WC later
        }
    
    def calculate_opex(self, capex: Dict) -> Dict[str, float]:
        """Calculate annual operating expenditure."""
        capacity = self.cfg.capacity_tpy
        fci = capex["fixed_capital_investment"]
        
        # Feedstock
        feedstock_cost = (capacity * self.cfg.feedstock_ratio * 
                         self.cfg.feedstock_cost_per_ton)
        
        # Maintenance
        maintenance = fci * self.cfg.maintenance_pct_capex
        
        # Labor
        labor = self.cfg.labor_cost_per_year
        admin = labor * self.cfg.admin_pct_labor
        
        # Overhead
        overhead = (labor + maintenance) * self.cfg.overhead_pct_labor_maintenance
        
        # Revenue-dependent costs (placeholder — updated when revenue known)
        r_and_d = 0  # Updated after revenue
        insurance = fci * self.cfg.insurance_pct_capex
        property_tax = fci * self.cfg.taxes_property_pct_capex
        
        opex = {
            "Feedstock": feedstock_cost,
            "Utilities": self.cfg.utility_cost_per_year,
            "Labor": labor,
            "Maintenance": maintenance,
            "Overhead": overhead,
            "Administrative": admin,
            "Insurance": insurance,
            "Property Tax": property_tax,
            "R&D": r_and_d,  # Will be updated with revenue
        }
        
        total_opex = sum(opex.values())
        opex["TOTAL (excl. depreciation)"] = total_opex
        
        return opex
    
    def calculate_revenue(self) -> Dict[str, float]:
        """Calculate annual revenue."""
        capacity = self.cfg.capacity_tpy
        return {
            "Product Sales": capacity * self.cfg.product_price_per_ton,
            "Byproduct Revenue": self.cfg.byproduct_revenue_per_year,
            "TOTAL Revenue": (capacity * self.cfg.product_price_per_ton + 
                             self.cfg.byproduct_revenue_per_year),
        }
    
    def run_dcf(self) -> pd.DataFrame:
        """Run the full 15-year DCF analysis."""
        # Calculate CAPEX and OPEX
        capex = self.calculate_capex()
        opex_base = self.calculate_opex(capex)
        revenue = self.calculate_revenue()
        
        # Update R&D cost based on revenue
        opex_base["R&D"] = revenue["TOTAL Revenue"] * self.cfg.r_and_d_pct_revenue
        opex_base["TOTAL (excl. depreciation)"] = sum(
            v for k, v in opex_base.items() if k != "TOTAL (excl. depreciation)"
        )
        
        # Working capital
        working_capital = opex_base["TOTAL (excl. depreciation)"] * self.cfg.working_capital_pct_opex
        capex["working_capital"] = working_capital
        capex["total_capital_investment"] = capex["fixed_capital_investment"] + working_capital
        
        fci = capex["fixed_capital_investment"]
        total_capital = capex["total_capital_investment"]
        
        # Depreciation
        salvage = fci * self.cfg.salvage_value_pct
        annual_depreciation = (fci - salvage) / self.cfg.depreciation_years
        
        # Cash flow projection
        years = list(range(1, self.cfg.project_life_years + 1))
        rows = []
        
        for yr in years:
            # Construction phase
            if yr <= self.cfg.construction_years:
                capex_spend = total_capital * self.cfg.construction_spend_profile[yr - 1]
                rows.append({
                    "Year": yr,
                    "Phase": "Construction",
                    "CAPEX": capex_spend,
                    "Revenue": 0,
                    "OPEX": 0,
                    "Depreciation": 0,
                    "EBIT": 0,
                    "Tax": 0,
                    "NOPAT": 0,
                    "Operating CF": -capex_spend,
                    "Investment CF": -capex_spend,
                    "Free Cash Flow": -capex_spend,
                    "Cumulative FCF": -capex_spend,
                    "Discount Factor": 1 / (1 + self.cfg.discount_rate) ** (yr - 0.5),
                    "PV FCF": -capex_spend / (1 + self.cfg.discount_rate) ** (yr - 0.5),
                })
                continue
            
            # Operating years
            op_yr = yr - self.cfg.construction_years
            
            # Tax calculation with holiday
            if op_yr <= self.cfg.china_income_tax_holiday_years:
                effective_tax = 0
            elif op_yr <= (self.cfg.china_income_tax_holiday_years + 
                          self.cfg.china_income_tax_half_years):
                effective_tax = self.cfg.tax_rate / 2
            else:
                effective_tax = self.cfg.tax_rate
            
            revenue_yr = revenue["TOTAL Revenue"]
            opex_yr = opex_base["TOTAL (excl. depreciation)"]
            
            # Depreciation runs out after depreciation_years
            if op_yr <= self.cfg.depreciation_years:
                dep = annual_depreciation
            else:
                dep = 0
            
            ebit = revenue_yr - opex_yr - dep
            tax = max(0, ebit * effective_tax)
            nopat = ebit - tax
            operating_cf = nopat + dep  # Add back depreciation
            
            # Final year: recover working capital + salvage
            inv_cf = 0
            if yr == self.cfg.project_life_years:
                inv_cf = working_capital + salvage
            
            fcf = operating_cf + inv_cf
            discount_factor = 1 / (1 + self.cfg.discount_rate) ** (yr - 0.5)
            pv_fcf = fcf * discount_factor
            
            rows.append({
                "Year": yr,
                "Phase": "Operation",
                "Revenue": revenue_yr,
                "OPEX": opex_yr,
                "Depreciation": dep,
                "EBIT": ebit,
                "Tax": tax,
                "Effective Tax Rate": effective_tax,
                "NOPAT": nopat,
                "Operating CF": operating_cf,
                "Investment CF": inv_cf,
                "Free Cash Flow": fcf,
                "Discount Factor": discount_factor,
                "PV FCF": pv_fcf,
            })
        
        df = pd.DataFrame(rows)
        
        # Calculate cumulative FCF
        df["Cumulative FCF"] = df["Free Cash Flow"].cumsum()
        
        # Calculate metrics
        npv = df["PV FCF"].sum()
        
        # IRR using numpy
        cf_array = df["Free Cash Flow"].values
        try:
            irr = np_irr(cf_array)
        except:
            irr = float('nan')
        
        # Payback period
        cumsum = df["Cumulative FCF"].values
        payback_idx = np.where(cumsum >= 0)[0]
        payback = payback_idx[0] + 1 if len(payback_idx) > 0 else float('inf')
        
        # ROI
        total_investment = abs(df[df["Phase"] == "Construction"]["Free Cash Flow"].sum())
        avg_annual_profit = df[df["Phase"] == "Operation"]["NOPAT"].mean()
        roi = (avg_annual_profit / total_investment) * 100
        
        self.results = {
            "npv": npv,
            "irr": irr * 100 if not np.isnan(irr) else None,
            "payback_years": payback,
            "roi_pct": roi,
            "total_capital": total_capital,
            "fixed_capital": fci,
            "annual_revenue": revenue["TOTAL Revenue"],
            "annual_opex": opex_base["TOTAL (excl. depreciation)"],
            "annual_depreciation": annual_depreciation,
            "annual_net_profit": revenue["TOTAL Revenue"] - opex_base["TOTAL (excl. depreciation)"] - annual_depreciation,
            "capex_detail": capex,
            "opex_detail": opex_base,
            "revenue_detail": revenue,
            "min_product_price": self.calc_mpsp(total_capital, opex_base),
        }
        
        return df
    
    def calc_mpsp(self, total_capital: float, opex: Dict) -> float:
        """Calculate Minimum Product Selling Price for NPV=0."""
        # Simplified: find price where NPV = 0 via iteration
        # MPSP = (annualized_capex + annual_opex) / capacity
        crf = (self.cfg.discount_rate * (1 + self.cfg.discount_rate) ** 
               self.cfg.project_life_years) / ((1 + self.cfg.discount_rate) ** 
               self.cfg.project_life_years - 1)
        annualized_capex = total_capital * crf
        annual_opex_tot = opex["TOTAL (excl. depreciation)"]
        return (annualized_capex + annual_opex_tot) / self.cfg.capacity_tpy
    
    def sensitivity_analysis(self, variables: List[str] = None) -> pd.DataFrame:
        """Run sensitivity analysis on key variables."""
        # Map property names to their backing fields for sensitivity
        property_map = {
            "total_equipment_cost": "equipment_reactors",  # Scale all equipment proportionally
        }
        
        if variables is None:
            variables = [
                "product_price_per_ton",
                "feedstock_cost_per_ton",
                "capacity_tpy",
                "discount_rate",
            ]
        
        if not self.results:
            self.run_dcf()
        base_npv = self.results["npv"]
        
        results = []
        for var in variables:
            if var == "total_equipment_cost":
                # Scale all equipment costs proportionally
                equipment_fields = [f for f in dir(self.cfg) if f.startswith("equipment_") and not f.startswith("equipment_cost")]
                base_vals = {f: getattr(self.cfg, f) for f in equipment_fields if isinstance(getattr(self.cfg, f), (int, float))}
                
                for pct in [-0.20, -0.10, 0, 0.10, 0.20]:
                    for f in base_vals:
                        setattr(self.cfg, f, base_vals[f] * (1 + pct))
                    self.run_dcf()
                    npv_new = self.results["npv"]
                    results.append({
                        "Variable": var,
                        "Change": f"{pct*100:+.0f}%",
                        "NPV": npv_new,
                        "NPV Change": npv_new - base_npv,
                    })
                # Reset
                for f, v in base_vals.items():
                    setattr(self.cfg, f, v)
            else:
                base_val = getattr(self.cfg, var)
                for pct in [-0.20, -0.10, 0, 0.10, 0.20]:
                    setattr(self.cfg, var, base_val * (1 + pct))
                    self.run_dcf()
                    npv_new = self.results["npv"]
                    results.append({
                        "Variable": var,
                        "Change": f"{pct*100:+.0f}%",
                        "NPV": npv_new,
                        "NPV Change": npv_new - base_npv,
                    })
                setattr(self.cfg, var, base_val)
        
        # Rerun with base values
        self.run_dcf()
        
        return pd.DataFrame(results)
    
    def print_report(self):
        """Print a formatted investment memorandum."""
        if not self.results:
            self.run_dcf()
        
        r = self.results
        print("=" * 70)
        print(f"  {self.cfg.project_name}")
        print(f"  INVESTMENT ANALYSIS REPORT")
        print("=" * 70)
        print(f"\n  Product:           {self.cfg.product}")
        print(f"  Location:           {self.cfg.location}")
        print(f"  Capacity:           {self.cfg.capacity_tpy:,.0f} tons/year")
        print(f"  Project Life:       {self.cfg.project_life_years} years")
        print()
        
        print("  ── CAPITAL EXPENDITURE ──")
        capex = r["capex_detail"]
        print(f"  Fixed Capital:       ${r['fixed_capital']:,.0f}")
        print(f"  Working Capital:     ${capex['working_capital']:,.0f}")
        print(f"  TOTAL INVESTMENT:    ${r['total_capital']:,.0f}")
        print()
        
        print("  ── ANNUAL OPERATIONS ──")
        print(f"  Revenue:             ${r['annual_revenue']:,.0f}")
        print(f"  OPEX:                ${r['annual_opex']:,.0f}")
        print(f"  Depreciation:        ${r['annual_depreciation']:,.0f}")
        print(f"  Net Profit (avg):    ${r['annual_net_profit']:,.0f}")
        print()
        
        print("  ── INVESTMENT METRICS ──")
        print(f"  NPV (@{self.cfg.discount_rate*100:.0f}%):        ${r['npv']:,.0f}")
        print(f"  IRR:                 {r['irr']:.1f}%" if r['irr'] else "  IRR: N/A")
        print(f"  Payback Period:      {r['payback_years']:.1f} years")
        print(f"  ROI:                 {r['roi_pct']:.1f}%")
        print(f"  MPSP:                ${r['min_product_price']:,.0f}/ton")
        print()
        
        print("  ⚠ PLACEHOLDER VALUES — update PlantConfig with actual specs")
        print("=" * 70)
    
    def export_to_json(self, filepath: str):
        """Export all results to JSON."""
        if not self.results:
            self.run_dcf()
        
        # Convert numpy types
        def convert(obj):
            if isinstance(obj, (np.integer,)):
                return int(obj)
            if isinstance(obj, (np.floating,)):
                return float(obj)
            if isinstance(obj, dict):
                return {k: convert(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [convert(v) for v in obj]
            return obj
        
        with open(filepath, 'w') as f:
            json.dump(convert(self.results), f, indent=2, ensure_ascii=False)
        print(f"✅ Results exported to {filepath}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chemicon DCF Model")
    parser.add_argument("--config", help="JSON config file")
    parser.add_argument("--sensitivity", action="store_true", help="Run sensitivity analysis")
    parser.add_argument("--export", help="Export results to JSON file")
    args = parser.parse_args()
    
    # Load config
    config = PlantConfig()
    if args.config and os.path.exists(args.config):
        with open(args.config) as f:
            data = json.load(f)
            for k, v in data.items():
                if hasattr(config, k):
                    setattr(config, k, v)
    
    # Run model
    model = DCFModel(config)
    df = model.run_dcf()
    
    # Print report
    model.print_report()
    
    # Sensitivity
    if args.sensitivity:
        print("\n" + "=" * 70)
        print("  SENSITIVITY ANALYSIS (NPV Impact)")
        print("=" * 70)
        sens = model.sensitivity_analysis()
        pivot = sens.pivot(index="Variable", columns="Change", values="NPV Change")
        print(pivot.to_string())
    
    # Export
    if args.export:
        model.export_to_json(args.export)
    
    # Print cash flow table
    print("\n" + "=" * 70)
    print("  CASH FLOW PROJECTION (USD)")
    print("=" * 70)
    cf_cols = ["Year", "Revenue", "OPEX", "Depreciation", "Free Cash Flow", "Cumulative FCF"]
    print(df[cf_cols].to_string(index=False))
