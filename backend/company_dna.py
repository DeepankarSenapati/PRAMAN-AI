"""
Mahindra Sovereign Company DNA & Deterministic Zero-Based Costing (ZBC) Engine.
All manufacturing rate cards, commodity indices, and cost formulas run 100% locally.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).parent / "data"
DNA_FILE = DATA_DIR / "company_dna.json"

DEFAULT_COMPANY_DNA: Dict[str, Any] = {
    "organization": "Mahindra & Mahindra Ltd. — Auto & Farm Sector (Strategic Sourcing & ZBC)",
    "currency": "INR",
    "version": "2026.12-Q4",
    "clusters": {
        "chakan_pune": {
            "id": "chakan_pune",
            "name": "Chakan / Pune Auto Cluster",
            "division": "Auto Sector (SUV / Born Electric)",
            "labor_rate_inr_hr": 295.0,
            "skilled_tech_rate_inr_hr": 410.0,
            "power_tariff_inr_kwh": 9.6,
            "factory_overhead_pct": 13.5,
            "sga_pct": 6.5,
            "target_supplier_margin_pct": 9.5,
            "default_oee_pct": 85.0,
            "logistics_per_kg_inr": 4.8,
            "machine_hour_rates": {
                "HPDC_650T": {"name": "650T Cold Chamber HPDC", "mhr_inr": 1950.0, "tonnage": 650, "process": "Casting"},
                "HPDC_850T": {"name": "850T Cold Chamber HPDC", "mhr_inr": 2480.0, "tonnage": 850, "process": "Casting"},
                "HPDC_1200T": {"name": "1200T Cold Chamber HPDC", "mhr_inr": 3350.0, "tonnage": 1200, "process": "Casting"},
                "TRIM_PRESS_60T": {"name": "60T Hydraulic Trim Press", "mhr_inr": 520.0, "tonnage": 60, "process": "Casting"},
                "SHOT_BLAST": {"name": "Tumblast Shot Blasting", "mhr_inr": 640.0, "tonnage": 0, "process": "Finishing"},
                "CNC_VMC_3AXIS": {"name": "3-Axis CNC Vertical Machining Center", "mhr_inr": 980.0, "tonnage": 0, "process": "Machining"},
                "CNC_HMC_4AXIS": {"name": "4-Axis CNC Horizontal Machining Center", "mhr_inr": 1480.0, "tonnage": 0, "process": "Machining"},
                "CNC_5AXIS": {"name": "5-Axis Simultaneous CNC Mill", "mhr_inr": 2350.0, "tonnage": 0, "process": "Machining"},
                "CNC_TURNING": {"name": "CNC Turning Center", "mhr_inr": 860.0, "tonnage": 0, "process": "Machining"},
                "FORGE_PRESS_1600T": {"name": "1600T Mechanical Forging Press", "mhr_inr": 3100.0, "tonnage": 1600, "process": "Forging"},
                "FORGE_PRESS_2500T": {"name": "2500T Mechanical Forging Press", "mhr_inr": 4450.0, "tonnage": 2500, "process": "Forging"},
                "INDUCTION_HEATER": {"name": "Billet Induction Heating Furnace", "mhr_inr": 890.0, "tonnage": 0, "process": "Forging"},
                "HEAT_TREAT_BATCH": {"name": "Continuous Quench & Temper Furnace", "mhr_inr": 1150.0, "tonnage": 0, "process": "Heat Treatment"},
                "STAMP_PRESS_400T": {"name": "400T Progressive Stamping Press", "mhr_inr": 1620.0, "tonnage": 400, "process": "Sheet Metal"},
                "STAMP_PRESS_800T": {"name": "800T Transfer / Progressive Press", "mhr_inr": 2650.0, "tonnage": 800, "process": "Sheet Metal"},
                "ROBOTIC_MIG": {"name": "6-Axis Robotic MIG Welding Cell", "mhr_inr": 1340.0, "tonnage": 0, "process": "Fabrication"},
                "LASER_CUTTER_6KW": {"name": "6kW Fiber Laser Blank Cutter", "mhr_inr": 1750.0, "tonnage": 0, "process": "Sheet Metal"},
                "ECOAT_LINE": {"name": "CED / E-Coat Surface Protection Line", "mhr_inr": 1220.0, "tonnage": 0, "process": "Coating"},
                "KOMAX_CUT_CRIMP": {"name": "Komax Automatic Cut-Strip-Crimp Line", "mhr_inr": 940.0, "tonnage": 0, "process": "Wiring Harness"},
                "ULTRASONIC_SPLICE": {"name": "Schunk Ultrasonic Wire Splicing Cell", "mhr_inr": 720.0, "tonnage": 0, "process": "Wiring Harness"},
                "HARNESS_BOARD": {"name": "Ergonomic Harness Routing & Taping Jig", "mhr_inr": 320.0, "tonnage": 0, "process": "Wiring Harness"},
                "INJ_MOLD_350T": {"name": "350T Electric Insert Overmolding Press", "mhr_inr": 1460.0, "tonnage": 350, "process": "EV Polymer"},
                "BUSBAR_STAMP_160T": {"name": "160T High-Speed Servo Busbar Press", "mhr_inr": 1390.0, "tonnage": 160, "process": "EV Busbar"},
                "LEAK_CMM_TEST": {"name": "Automated Helium Leak / CMM / EOL Test Rig", "mhr_inr": 880.0, "tonnage": 0, "process": "Quality / EOL"}
            }
        },
        "chennai_mrv": {
            "id": "chennai_mrv",
            "name": "Chennai / MRV EV Hub",
            "division": "Mahindra Research Valley & EV Powertrain",
            "labor_rate_inr_hr": 280.0,
            "skilled_tech_rate_inr_hr": 395.0,
            "power_tariff_inr_kwh": 8.9,
            "factory_overhead_pct": 12.8,
            "sga_pct": 6.2,
            "target_supplier_margin_pct": 9.0,
            "default_oee_pct": 86.0,
            "logistics_per_kg_inr": 4.2,
            "machine_hour_rates": {
                "HPDC_650T": {"name": "650T Cold Chamber HPDC", "mhr_inr": 1880.0, "tonnage": 650, "process": "Casting"},
                "HPDC_850T": {"name": "850T Cold Chamber HPDC", "mhr_inr": 2390.0, "tonnage": 850, "process": "Casting"},
                "HPDC_1200T": {"name": "1200T Cold Chamber HPDC", "mhr_inr": 3220.0, "tonnage": 1200, "process": "Casting"},
                "TRIM_PRESS_60T": {"name": "60T Hydraulic Trim Press", "mhr_inr": 495.0, "tonnage": 60, "process": "Casting"},
                "SHOT_BLAST": {"name": "Tumblast Shot Blasting", "mhr_inr": 610.0, "tonnage": 0, "process": "Finishing"},
                "CNC_VMC_3AXIS": {"name": "3-Axis CNC Vertical Machining Center", "mhr_inr": 940.0, "tonnage": 0, "process": "Machining"},
                "CNC_HMC_4AXIS": {"name": "4-Axis CNC Horizontal Machining Center", "mhr_inr": 1410.0, "tonnage": 0, "process": "Machining"},
                "CNC_5AXIS": {"name": "5-Axis Simultaneous CNC Mill", "mhr_inr": 2250.0, "tonnage": 0, "process": "Machining"},
                "CNC_TURNING": {"name": "CNC Turning Center", "mhr_inr": 820.0, "tonnage": 0, "process": "Machining"},
                "FORGE_PRESS_1600T": {"name": "1600T Mechanical Forging Press", "mhr_inr": 2980.0, "tonnage": 1600, "process": "Forging"},
                "FORGE_PRESS_2500T": {"name": "2500T Mechanical Forging Press", "mhr_inr": 4280.0, "tonnage": 2500, "process": "Forging"},
                "INDUCTION_HEATER": {"name": "Billet Induction Heating Furnace", "mhr_inr": 850.0, "tonnage": 0, "process": "Forging"},
                "HEAT_TREAT_BATCH": {"name": "Continuous Quench & Temper Furnace", "mhr_inr": 1090.0, "tonnage": 0, "process": "Heat Treatment"},
                "STAMP_PRESS_400T": {"name": "400T Progressive Stamping Press", "mhr_inr": 1560.0, "tonnage": 400, "process": "Sheet Metal"},
                "STAMP_PRESS_800T": {"name": "800T Transfer / Progressive Press", "mhr_inr": 2540.0, "tonnage": 800, "process": "Sheet Metal"},
                "ROBOTIC_MIG": {"name": "6-Axis Robotic MIG Welding Cell", "mhr_inr": 1290.0, "tonnage": 0, "process": "Fabrication"},
                "LASER_CUTTER_6KW": {"name": "6kW Fiber Laser Blank Cutter", "mhr_inr": 1680.0, "tonnage": 0, "process": "Sheet Metal"},
                "ECOAT_LINE": {"name": "CED / E-Coat Surface Protection Line", "mhr_inr": 1170.0, "tonnage": 0, "process": "Coating"},
                "KOMAX_CUT_CRIMP": {"name": "Komax Automatic Cut-Strip-Crimp Line", "mhr_inr": 890.0, "tonnage": 0, "process": "Wiring Harness"},
                "ULTRASONIC_SPLICE": {"name": "Schunk Ultrasonic Wire Splicing Cell", "mhr_inr": 690.0, "tonnage": 0, "process": "Wiring Harness"},
                "HARNESS_BOARD": {"name": "Ergonomic Harness Routing & Taping Jig", "mhr_inr": 300.0, "tonnage": 0, "process": "Wiring Harness"},
                "INJ_MOLD_350T": {"name": "350T Electric Insert Overmolding Press", "mhr_inr": 1410.0, "tonnage": 350, "process": "EV Polymer"},
                "BUSBAR_STAMP_160T": {"name": "160T High-Speed Servo Busbar Press", "mhr_inr": 1320.0, "tonnage": 160, "process": "EV Busbar"},
                "LEAK_CMM_TEST": {"name": "Automated Helium Leak / CMM / EOL Test Rig", "mhr_inr": 840.0, "tonnage": 0, "process": "Quality / EOL"}
            }
        },
        "nashik": {
            "id": "nashik",
            "name": "Nashik Manufacturing Hub",
            "division": "Auto Sector (Scorpio-N / Thar / Bolero)",
            "labor_rate_inr_hr": 265.0,
            "skilled_tech_rate_inr_hr": 370.0,
            "power_tariff_inr_kwh": 9.3,
            "factory_overhead_pct": 12.5,
            "sga_pct": 6.0,
            "target_supplier_margin_pct": 9.0,
            "default_oee_pct": 84.0,
            "logistics_per_kg_inr": 5.4,
            "machine_hour_rates": {
                "HPDC_650T": {"name": "650T Cold Chamber HPDC", "mhr_inr": 1840.0, "tonnage": 650, "process": "Casting"},
                "HPDC_850T": {"name": "850T Cold Chamber HPDC", "mhr_inr": 2340.0, "tonnage": 850, "process": "Casting"},
                "HPDC_1200T": {"name": "1200T Cold Chamber HPDC", "mhr_inr": 3180.0, "tonnage": 1200, "process": "Casting"},
                "TRIM_PRESS_60T": {"name": "60T Hydraulic Trim Press", "mhr_inr": 485.0, "tonnage": 60, "process": "Casting"},
                "SHOT_BLAST": {"name": "Tumblast Shot Blasting", "mhr_inr": 590.0, "tonnage": 0, "process": "Finishing"},
                "CNC_VMC_3AXIS": {"name": "3-Axis CNC Vertical Machining Center", "mhr_inr": 910.0, "tonnage": 0, "process": "Machining"},
                "CNC_HMC_4AXIS": {"name": "4-Axis CNC Horizontal Machining Center", "mhr_inr": 1380.0, "tonnage": 0, "process": "Machining"},
                "CNC_5AXIS": {"name": "5-Axis Simultaneous CNC Mill", "mhr_inr": 2210.0, "tonnage": 0, "process": "Machining"},
                "CNC_TURNING": {"name": "CNC Turning Center", "mhr_inr": 800.0, "tonnage": 0, "process": "Machining"},
                "FORGE_PRESS_1600T": {"name": "1600T Mechanical Forging Press", "mhr_inr": 2920.0, "tonnage": 1600, "process": "Forging"},
                "FORGE_PRESS_2500T": {"name": "2500T Mechanical Forging Press", "mhr_inr": 4190.0, "tonnage": 2500, "process": "Forging"},
                "INDUCTION_HEATER": {"name": "Billet Induction Heating Furnace", "mhr_inr": 840.0, "tonnage": 0, "process": "Forging"},
                "HEAT_TREAT_BATCH": {"name": "Continuous Quench & Temper Furnace", "mhr_inr": 1080.0, "tonnage": 0, "process": "Heat Treatment"},
                "STAMP_PRESS_400T": {"name": "400T Progressive Stamping Press", "mhr_inr": 1520.0, "tonnage": 400, "process": "Sheet Metal"},
                "STAMP_PRESS_800T": {"name": "800T Transfer / Progressive Press", "mhr_inr": 2490.0, "tonnage": 800, "process": "Sheet Metal"},
                "ROBOTIC_MIG": {"name": "6-Axis Robotic MIG Welding Cell", "mhr_inr": 1260.0, "tonnage": 0, "process": "Fabrication"},
                "LASER_CUTTER_6KW": {"name": "6kW Fiber Laser Blank Cutter", "mhr_inr": 1640.0, "tonnage": 0, "process": "Sheet Metal"},
                "ECOAT_LINE": {"name": "CED / E-Coat Surface Protection Line", "mhr_inr": 1150.0, "tonnage": 0, "process": "Coating"},
                "KOMAX_CUT_CRIMP": {"name": "Komax Automatic Cut-Strip-Crimp Line", "mhr_inr": 870.0, "tonnage": 0, "process": "Wiring Harness"},
                "ULTRASONIC_SPLICE": {"name": "Schunk Ultrasonic Wire Splicing Cell", "mhr_inr": 670.0, "tonnage": 0, "process": "Wiring Harness"},
                "HARNESS_BOARD": {"name": "Ergonomic Harness Routing & Taping Jig", "mhr_inr": 290.0, "tonnage": 0, "process": "Wiring Harness"},
                "INJ_MOLD_350T": {"name": "350T Electric Insert Overmolding Press", "mhr_inr": 1380.0, "tonnage": 350, "process": "EV Polymer"},
                "BUSBAR_STAMP_160T": {"name": "160T High-Speed Servo Busbar Press", "mhr_inr": 1290.0, "tonnage": 160, "process": "EV Busbar"},
                "LEAK_CMM_TEST": {"name": "Automated Helium Leak / CMM / EOL Test Rig", "mhr_inr": 810.0, "tonnage": 0, "process": "Quality / EOL"}
            }
        },
        "zaheerabad": {
            "id": "zaheerabad",
            "name": "Zaheerabad FES & LCV Cluster",
            "division": "Farm Equipment Sector & Commercial Vehicles",
            "labor_rate_inr_hr": 245.0,
            "skilled_tech_rate_inr_hr": 345.0,
            "power_tariff_inr_kwh": 8.4,
            "factory_overhead_pct": 11.8,
            "sga_pct": 5.8,
            "target_supplier_margin_pct": 8.8,
            "default_oee_pct": 83.0,
            "logistics_per_kg_inr": 5.8,
            "machine_hour_rates": {
                "HPDC_650T": {"name": "650T Cold Chamber HPDC", "mhr_inr": 1760.0, "tonnage": 650, "process": "Casting"},
                "HPDC_850T": {"name": "850T Cold Chamber HPDC", "mhr_inr": 2250.0, "tonnage": 850, "process": "Casting"},
                "HPDC_1200T": {"name": "1200T Cold Chamber HPDC", "mhr_inr": 3050.0, "tonnage": 1200, "process": "Casting"},
                "TRIM_PRESS_60T": {"name": "60T Hydraulic Trim Press", "mhr_inr": 460.0, "tonnage": 60, "process": "Casting"},
                "SHOT_BLAST": {"name": "Tumblast Shot Blasting", "mhr_inr": 560.0, "tonnage": 0, "process": "Finishing"},
                "CNC_VMC_3AXIS": {"name": "3-Axis CNC Vertical Machining Center", "mhr_inr": 870.0, "tonnage": 0, "process": "Machining"},
                "CNC_HMC_4AXIS": {"name": "4-Axis CNC Horizontal Machining Center", "mhr_inr": 1320.0, "tonnage": 0, "process": "Machining"},
                "CNC_5AXIS": {"name": "5-Axis Simultaneous CNC Mill", "mhr_inr": 2120.0, "tonnage": 0, "process": "Machining"},
                "CNC_TURNING": {"name": "CNC Turning Center", "mhr_inr": 760.0, "tonnage": 0, "process": "Machining"},
                "FORGE_PRESS_1600T": {"name": "1600T Mechanical Forging Press", "mhr_inr": 2800.0, "tonnage": 1600, "process": "Forging"},
                "FORGE_PRESS_2500T": {"name": "2500T Mechanical Forging Press", "mhr_inr": 4020.0, "tonnage": 2500, "process": "Forging"},
                "INDUCTION_HEATER": {"name": "Billet Induction Heating Furnace", "mhr_inr": 800.0, "tonnage": 0, "process": "Forging"},
                "HEAT_TREAT_BATCH": {"name": "Continuous Quench & Temper Furnace", "mhr_inr": 1030.0, "tonnage": 0, "process": "Heat Treatment"},
                "STAMP_PRESS_400T": {"name": "400T Progressive Stamping Press", "mhr_inr": 1450.0, "tonnage": 400, "process": "Sheet Metal"},
                "STAMP_PRESS_800T": {"name": "800T Transfer / Progressive Press", "mhr_inr": 2380.0, "tonnage": 800, "process": "Sheet Metal"},
                "ROBOTIC_MIG": {"name": "6-Axis Robotic MIG Welding Cell", "mhr_inr": 1210.0, "tonnage": 0, "process": "Fabrication"},
                "LASER_CUTTER_6KW": {"name": "6kW Fiber Laser Blank Cutter", "mhr_inr": 1580.0, "tonnage": 0, "process": "Sheet Metal"},
                "ECOAT_LINE": {"name": "CED / E-Coat Surface Protection Line", "mhr_inr": 1100.0, "tonnage": 0, "process": "Coating"},
                "KOMAX_CUT_CRIMP": {"name": "Komax Automatic Cut-Strip-Crimp Line", "mhr_inr": 830.0, "tonnage": 0, "process": "Wiring Harness"},
                "ULTRASONIC_SPLICE": {"name": "Schunk Ultrasonic Wire Splicing Cell", "mhr_inr": 640.0, "tonnage": 0, "process": "Wiring Harness"},
                "HARNESS_BOARD": {"name": "Ergonomic Harness Routing & Taping Jig", "mhr_inr": 275.0, "tonnage": 0, "process": "Wiring Harness"},
                "INJ_MOLD_350T": {"name": "350T Electric Insert Overmolding Press", "mhr_inr": 1330.0, "tonnage": 350, "process": "EV Polymer"},
                "BUSBAR_STAMP_160T": {"name": "160T High-Speed Servo Busbar Press", "mhr_inr": 1240.0, "tonnage": 160, "process": "EV Busbar"},
                "LEAK_CMM_TEST": {"name": "Automated Helium Leak / CMM / EOL Test Rig", "mhr_inr": 780.0, "tonnage": 0, "process": "Quality / EOL"}
            }
        }
    },
    "materials": {
        "ADC12": {
            "code": "ADC12",
            "name": "Aluminum Alloy ADC12 / AlSi9Cu3 (HPDC)",
            "rate_inr_kg": 268.0,
            "scrap_recovery_pct": 72.0,
            "density_g_cm3": 2.71,
            "index_source": "LME + Nalco/Hindalco Dec 2026 Spot"
        },
        "A356_T6": {
            "code": "A356_T6",
            "name": "Structural Aluminum A356-T6 (GDC/LPDC)",
            "rate_inr_kg": 296.0,
            "scrap_recovery_pct": 74.0,
            "density_g_cm3": 2.68,
            "index_source": "LME + Domestic Ingot Index"
        },
        "42CrMo4": {
            "code": "42CrMo4",
            "name": "Forging Alloy Steel 42CrMo4 / EN19",
            "rate_inr_kg": 118.0,
            "scrap_recovery_pct": 36.0,
            "density_g_cm3": 7.85,
            "index_source": "JSW / Mahindra Sanyo Special Steel Index"
        },
        "HSLA_340": {
            "code": "HSLA_340",
            "name": "High-Strength Low-Alloy Coil HSLA 340 / DP590",
            "rate_inr_kg": 88.0,
            "scrap_recovery_pct": 42.0,
            "density_g_cm3": 7.85,
            "index_source": "Tata Steel / AMNS India Auto Coil Index"
        },
        "ETP_CU": {
            "code": "ETP_CU",
            "name": "Electrolytic Tough Pitch Copper C11000 (Busbar/Wire)",
            "rate_inr_kg": 915.0,
            "scrap_recovery_pct": 84.0,
            "density_g_cm3": 8.96,
            "index_source": "LME Copper + Hindalco Birla Copper"
        },
        "PPS_GF40": {
            "code": "PPS_GF40",
            "name": "EV High-Temp Polymer PPS-GF40 (Overmold)",
            "rate_inr_kg": 485.0,
            "scrap_recovery_pct": 12.0,
            "density_g_cm3": 1.65,
            "index_source": "Toray / Celanese India Resin Contract"
        },
        "SG500_7": {
            "code": "SG500_7",
            "name": "Ductile Cast Iron SG500/7",
            "rate_inr_kg": 94.0,
            "scrap_recovery_pct": 45.0,
            "density_g_cm3": 7.15,
            "index_source": "Domestic Pig Iron + Ferro-Silicon Index"
        }
    },
    "commercial_guardrails": {
        "max_acceptable_variance_pct": 5.0,
        "default_program_life_years": 5,
        "default_batch_size": 2500,
        "quality_rejection_cap_pct": 1.8,
        "packaging_pct_of_mfg": 1.6
    }
}


def load_company_dna() -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DNA_FILE.exists():
        save_company_dna(DEFAULT_COMPANY_DNA)
        return copy.deepcopy(DEFAULT_COMPANY_DNA)
    with open(DNA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_company_dna(dna: Dict[str, Any]) -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DNA_FILE, "w", encoding="utf-8") as f:
        json.dump(dna, f, indent=2)
    return dna


def reset_company_dna() -> Dict[str, Any]:
    return save_company_dna(copy.deepcopy(DEFAULT_COMPANY_DNA))


def calculate_should_cost(
    *,
    dna: Dict[str, Any],
    cluster_id: str,
    material_code: str,
    net_weight_kg: float,
    scrap_pct: float,
    operations: List[Dict[str, Any]],
    bought_out_components: Optional[List[Dict[str, Any]]] = None,
    tooling_cost_inr: float = 0.0,
    annual_volume: int = 60000,
    program_years: int = 5,
    batch_size: int = 2500,
    rejection_pct: float = 1.5,
    material_rate_override: Optional[float] = None,
    margin_pct_override: Optional[float] = None,
    overhead_pct_override: Optional[float] = None,
    sga_pct_override: Optional[float] = None,
    oee_pct_override: Optional[float] = None,
) -> Dict[str, Any]:
    """
    100% deterministic, formula-auditable Zero-Based Costing (ZBC) calculator.
    Mirrors Mahindra Auto & Farm ZBC sheet methodology down to ₹0.01/pc.
    """
    clusters = dna["clusters"]
    cluster = clusters.get(cluster_id) or clusters["chakan_pune"]
    materials = dna["materials"]
    mat = materials.get(material_code) or materials["ADC12"]
    guardrails = dna["commercial_guardrails"]

    mat_rate = float(material_rate_override) if material_rate_override is not None else float(mat["rate_inr_kg"])
    scrap_recovery = float(mat["scrap_recovery_pct"]) / 100.0
    oee = (float(oee_pct_override) if oee_pct_override is not None else float(cluster["default_oee_pct"])) / 100.0
    oee = max(0.35, min(0.99, oee))

    # 1. Raw Material Cost (Gross - Scrap Recovery Credit)
    scrap_frac = max(0.0, min(0.80, float(scrap_pct) / 100.0))
    gross_weight_kg = net_weight_kg / max(0.2, (1.0 - scrap_frac))
    scrap_weight_kg = max(0.0, gross_weight_kg - net_weight_kg)
    gross_material_cost = gross_weight_kg * mat_rate
    scrap_credit = scrap_weight_kg * mat_rate * scrap_recovery
    net_material_cost = max(0.0, gross_material_cost - scrap_credit)

    # 2. Bought-Out Child Parts (e.g., sealed connectors, studs, thermal pads, inserts)
    bop_items = bought_out_components or []
    bop_breakdown = []
    bop_total = 0.0
    for item in bop_items:
        qty = float(item.get("qty", 1))
        unit_cost = float(item.get("unit_cost_inr", 0))
        line_cost = round(qty * unit_cost, 2)
        bop_total += line_cost
        bop_breakdown.append({
            "name": item.get("name", "Child Part"),
            "qty": qty,
            "unit_cost_inr": unit_cost,
            "total_inr": line_cost,
        })

    # 3. Operation-by-Operation Conversion Cost
    mhr_table = cluster["machine_hour_rates"]
    labor_rate = float(cluster["labor_rate_inr_hr"])
    op_breakdown = []
    conversion_total = 0.0

    for idx, op in enumerate(operations):
        m_code = op.get("machine_code", "CNC_VMC_3AXIS")
        m_info = mhr_table.get(m_code) or {
            "name": op.get("machine_name", m_code),
            "mhr_inr": float(op.get("mhr_override", 1200.0)),
            "tonnage": 0,
            "process": op.get("process", "General"),
        }
        mhr = float(op.get("mhr_override")) if op.get("mhr_override") is not None else float(m_info["mhr_inr"])
        cycle_sec = max(1.0, float(op.get("cycle_time_sec", 30.0)))
        cavities = max(1, int(op.get("cavities", 1)))
        operators = max(0.0, float(op.get("operators", 1.0)))
        setup_min = max(0.0, float(op.get("setup_time_min", 45.0)))

        eff_cycle_hr = (cycle_sec / 3600.0) / (cavities * oee)
        machine_cost = eff_cycle_hr * mhr
        labor_cost = eff_cycle_hr * (operators * labor_rate)
        setup_cost = ((setup_min / 60.0) * (mhr + operators * labor_rate)) / max(1, batch_size)
        op_total = machine_cost + labor_cost + setup_cost
        conversion_total += op_total

        op_breakdown.append({
            "op_no": op.get("op_no", f"OP{(idx + 1) * 10}"),
            "name": op.get("name", m_info["name"]),
            "machine_code": m_code,
            "machine_name": m_info["name"],
            "cycle_time_sec": round(cycle_sec, 1),
            "cavities": cavities,
            "operators": operators,
            "setup_time_min": round(setup_min, 1),
            "mhr_inr": round(mhr, 2),
            "machine_cost_inr": round(machine_cost, 2),
            "labor_cost_inr": round(labor_cost, 2),
            "setup_cost_inr": round(setup_cost, 2),
            "total_cost_inr": round(op_total, 2),
            "rationale": op.get("rationale", ""),
        })

    # 4. Quality Rejection, Tooling Amortization, Packaging & Logistics
    direct_mfg_cost = net_material_cost + bop_total + conversion_total
    rej_cost = direct_mfg_cost * (max(0.0, float(rejection_pct)) / 100.0)
    lifetime_volume = max(1, int(annual_volume) * max(1, int(program_years)))
    tooling_per_part = float(tooling_cost_inr) / lifetime_volume
    packaging_cost = direct_mfg_cost * (float(guardrails["packaging_pct_of_mfg"]) / 100.0)
    logistics_cost = max(4.0, net_weight_kg * float(cluster["logistics_per_kg_inr"]))

    # 5. Factory Overhead, SG&A, and Target Supplier Margin
    oh_pct = float(overhead_pct_override) if overhead_pct_override is not None else float(cluster["factory_overhead_pct"])
    sga_pct = float(sga_pct_override) if sga_pct_override is not None else float(cluster["sga_pct"])
    margin_pct = float(margin_pct_override) if margin_pct_override is not None else float(cluster["target_supplier_margin_pct"])

    # Standard automotive ZBC: Overhead applies on Conversion + Quality; SG&A on Total Mfg; Margin on Total Cost
    overhead_cost = (conversion_total + rej_cost) * (oh_pct / 100.0)
    total_mfg_cost = direct_mfg_cost + rej_cost + overhead_cost + tooling_per_part + packaging_cost + logistics_cost
    sga_cost = total_mfg_cost * (sga_pct / 100.0)
    subtotal_before_margin = total_mfg_cost + sga_cost
    margin_cost = subtotal_before_margin * (margin_pct / 100.0)
    should_cost_total = subtotal_before_margin + margin_cost

    return {
        "cluster_id": cluster["id"],
        "cluster_name": cluster["name"],
        "material_code": mat["code"],
        "material_name": mat["name"],
        "material_rate_inr_kg": round(mat_rate, 2),
        "assumptions": {
            "net_weight_kg": round(net_weight_kg, 3),
            "gross_weight_kg": round(gross_weight_kg, 3),
            "scrap_weight_kg": round(scrap_weight_kg, 3),
            "scrap_pct": round(scrap_pct, 1),
            "scrap_recovery_pct": round(scrap_recovery * 100.0, 1),
            "oee_pct": round(oee * 100.0, 1),
            "annual_volume": int(annual_volume),
            "program_years": int(program_years),
            "lifetime_volume": lifetime_volume,
            "batch_size": int(batch_size),
            "tooling_cost_inr": round(float(tooling_cost_inr), 2),
            "rejection_pct": round(float(rejection_pct), 2),
            "overhead_pct": round(oh_pct, 2),
            "sga_pct": round(sga_pct, 2),
            "margin_pct": round(margin_pct, 2),
            "labor_rate_inr_hr": round(labor_rate, 2),
        },
        "cost_buckets": {
            "gross_material_inr": round(gross_material_cost, 2),
            "scrap_credit_inr": round(-scrap_credit, 2),
            "net_material_inr": round(net_material_cost, 2),
            "bought_out_parts_inr": round(bop_total, 2),
            "conversion_inr": round(conversion_total, 2),
            "rejection_inr": round(rej_cost, 2),
            "overhead_inr": round(overhead_cost, 2),
            "tooling_amort_inr": round(tooling_per_part, 2),
            "packaging_logistics_inr": round(packaging_cost + logistics_cost, 2),
            "sga_inr": round(sga_cost, 2),
            "supplier_margin_inr": round(margin_cost, 2),
            "should_cost_total_inr": round(should_cost_total, 2),
        },
        "operations": op_breakdown,
        "bought_out_components": bop_breakdown,
    }


def analyze_supplier_quotes(
    should_cost_result: Dict[str, Any],
    quotes: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Normalize multi-vendor RFQ quotes against the deterministic Mahindra ZBC baseline.
    Pinpoints exact bucket-level variances and annual program savings in INR Crores.
    """
    buckets = should_cost_result["cost_buckets"]
    sc_total = buckets["should_cost_total_inr"]
    sc_mat_bop = buckets["net_material_inr"] + buckets["bought_out_parts_inr"]
    sc_conv_oh = buckets["conversion_inr"] + buckets["rejection_inr"] + buckets["overhead_inr"]
    sc_tool = buckets["tooling_amort_inr"]
    sc_comm = buckets["packaging_logistics_inr"] + buckets["sga_inr"] + buckets["supplier_margin_inr"]
    annual_vol = should_cost_result["assumptions"]["annual_volume"]
    program_yrs = should_cost_result["assumptions"]["program_years"]

    normalized = []
    for q in quotes:
        q_mat = float(q.get("material_and_bop_inr", 0))
        q_conv = float(q.get("conversion_and_oh_inr", 0))
        q_tool = float(q.get("tooling_amort_inr", 0))
        q_comm = float(q.get("commercial_margin_pkg_inr", 0))
        q_total = float(q.get("quoted_total_inr", round(q_mat + q_conv + q_tool + q_comm, 2)))

        var_total = round(q_total - sc_total, 2)
        var_pct = round((var_total / max(1.0, sc_total)) * 100.0, 1)
        var_mat = round(q_mat - sc_mat_bop, 2)
        var_conv = round(q_conv - sc_conv_oh, 2)
        var_tool = round(q_tool - sc_tool, 2)
        var_comm = round(q_comm - sc_comm, 2)

        annual_saving_inr = max(0.0, var_total * annual_vol)
        annual_saving_cr = round(annual_saving_inr / 1e7, 2)
        program_saving_cr = round((annual_saving_inr * program_yrs) / 1e7, 2)

        # Identify primary cost-padding driver
        drivers = [
            ("Material / Scrap Yield", var_mat),
            ("Process / Machine MHR & Cycle Time", var_conv),
            ("Tooling Amortization", var_tool),
            ("Commercial Margin / Overhead", var_comm),
        ]
        top_driver = max(drivers, key=lambda x: x[1])

        status = "ON_TARGET"
        if var_pct > 15.0:
            status = "HIGH_OVERQUOTE"
        elif var_pct > 5.0:
            status = "NEGOTIATE"
        elif var_pct < -6.0:
            status = "SUSPICIOUSLY_LOW_RISK"

        normalized.append({
            **q,
            "quoted_total_inr": round(q_total, 2),
            "should_cost_inr": round(sc_total, 2),
            "variance_inr": var_total,
            "variance_pct": var_pct,
            "status": status,
            "bucket_comparison": {
                "material_and_bop": {"quoted": round(q_mat, 2), "should_cost": round(sc_mat_bop, 2), "variance": var_mat},
                "conversion_and_oh": {"quoted": round(q_conv, 2), "should_cost": round(sc_conv_oh, 2), "variance": var_conv},
                "tooling_amort": {"quoted": round(q_tool, 2), "should_cost": round(sc_tool, 2), "variance": var_tool},
                "commercial_margin_pkg": {"quoted": round(q_comm, 2), "should_cost": round(sc_comm, 2), "variance": var_comm},
            },
            "top_variance_driver": top_driver[0],
            "top_variance_inr": top_driver[1],
            "annual_savings_cr": annual_saving_cr,
            "program_savings_cr": program_saving_cr,
        })

    normalized.sort(key=lambda x: x["quoted_total_inr"])
    l1_quote = normalized[0] if normalized else None
    avg_quote = round(sum(x["quoted_total_inr"] for x in normalized) / len(normalized), 2) if normalized else sc_total
    avg_saving_cr = round(max(0.0, (avg_quote - sc_total) * annual_vol) / 1e7, 2)

    return {
        "should_cost_inr": round(sc_total, 2),
        "target_band_low_inr": round(sc_total * 0.96, 2),
        "target_band_high_inr": round(sc_total * 1.04, 2),
        "l1_supplier": l1_quote["supplier_name"] if l1_quote else None,
        "l1_quoted_inr": l1_quote["quoted_total_inr"] if l1_quote else None,
        "l1_variance_pct": l1_quote["variance_pct"] if l1_quote else None,
        "l1_annual_savings_cr": l1_quote["annual_savings_cr"] if l1_quote else 0.0,
        "avg_quoted_inr": avg_quote,
        "avg_annual_savings_cr": avg_saving_cr,
        "quotes": normalized,
    }
