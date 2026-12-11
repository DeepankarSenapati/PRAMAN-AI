"""
Mahindra Auto, Farm & Born Electric (INGLO) Benchmark Part Catalog.
Covers all 4 classic LevelPlane mechanical commodities PLUS an EV Hybrid Powertrain Busbar
that breaks past LevelPlane's mechanical-only ceiling.
"""
from __future__ import annotations

from typing import Any, Dict, List

SAMPLE_PARTS: List[Dict[str, Any]] = [
    {
        "id": "xuve9-rear-knuckle",
        "part_number": "MM-INGLO-3104-KNK-R04",
        "part_name": "Rear Subframe Suspension Knuckle (LH/RH)",
        "vehicle_program": "XUV.e9 / INGLO Born Electric Platform",
        "division": "Auto Sector — EV Chassis",
        "commodity": "Casting & Machining",
        "cluster_id": "chakan_pune",
        "material_code": "ADC12",
        "annual_volume": 72000,
        "program_years": 5,
        "batch_size": 3000,
        "target_weight_kg": 2.42,
        "rfq_id": "RFQ-MM-2026-8841",
        "drawing_revision": "REV 04 (ECO-2026-419)",
        "blueprint_style": "casting_knuckle",
        "drawing_summary": (
            "HPDC Aluminum Alloy ADC12 structural rear knuckle, overall envelope 268 x 194 x 96 mm, "
            "net machined mass 2.42 kg, 4x M12x1.5 caliper/hub bosses, Ø72.00 +0.025/-0.000 bearing bore "
            "(Ra 0.8, cylindricity 0.015), 2x Ø14.2 bushing bores (position ⌖ Ø0.05 A B), wall thickness 4.5 mm nominal, "
            "X-ray ASTM E505 Level 2 porosity spec on boss zones, 100% pressure/CMM check on bore axis."
        ),
        "baseline_seed": {
            "net_weight_kg": 2.42,
            "scrap_pct": 11.5,
            "tooling_cost_inr": 6800000.0,
            "rejection_pct": 1.8,
            "bought_out_components": [
                {"name": "Pressed Steel Thread Inserts (M12x1.5)", "qty": 2, "unit_cost_inr": 14.5}
            ],
            "operations": [
                {"op_no": "OP10", "name": "High-Pressure Die Casting (1-Cavity)", "machine_code": "HPDC_850T", "cycle_time_sec": 62, "cavities": 1, "operators": 1.0, "setup_time_min": 90, "rationale": "Projected area 415 cm² requires ~760T clamping force; 850T press is optimal fit."},
                {"op_no": "OP20", "name": "Hydraulic Gate/Runner Trimming", "machine_code": "TRIM_PRESS_60T", "cycle_time_sec": 22, "cavities": 1, "operators": 1.0, "setup_time_min": 35, "rationale": "Automated trim die removes biscuits and overflow gates."},
                {"op_no": "OP30", "name": "Tumblast Shot Blasting & Deburring", "machine_code": "SHOT_BLAST", "cycle_time_sec": 18, "cavities": 4, "operators": 0.5, "setup_time_min": 20, "rationale": "Batch blasting 4 parts/load for flash removal and surface uniformity."},
                {"op_no": "OP40", "name": "5-Axis CNC Precision Boring & Drilling", "machine_code": "CNC_5AXIS", "cycle_time_sec": 168, "cavities": 1, "operators": 0.5, "setup_time_min": 65, "rationale": "Ø72 H7 bearing bore + 4x M12 tapped holes + datum A/B/C milling in single clamping."},
                {"op_no": "OP50", "name": "CMM Bore Audit & Porosity/Leak Inspection", "machine_code": "LEAK_CMM_TEST", "cycle_time_sec": 45, "cavities": 1, "operators": 0.5, "setup_time_min": 15, "rationale": "Automated fixture gauge + 100% hub bore air-gauge verification."}
            ]
        },
        "supplier_quotes": [
            {
                "supplier_id": "SUP-01",
                "supplier_name": "Endurance Precision Castings (Chakan)",
                "location": "Chakan, Pune",
                "lead_time_weeks": 14,
                "quoted_total_inr": 1368.0,
                "material_and_bop_inr": 815.0,
                "conversion_and_oh_inr": 368.0,
                "tooling_amort_inr": 31.0,
                "commercial_margin_pkg_inr": 154.0,
                "supplier_notes": "Quoted on 1200T HPDC cell due to 850T line congestion; assumes 17% melt/runner scrap and 220s CNC cycle."
            },
            {
                "supplier_id": "SUP-02",
                "supplier_name": "Rico Auto Light-Metals (Manesar/Pune)",
                "location": "Pune Cluster",
                "lead_time_weeks": 12,
                "quoted_total_inr": 1254.0,
                "material_and_bop_inr": 768.0,
                "conversion_and_oh_inr": 322.0,
                "tooling_amort_inr": 25.0,
                "commercial_margin_pkg_inr": 139.0,
                "supplier_notes": "850T HPDC cell proposed; 4-axis HMC + secondary VMC setup (two fixtures); 14% scrap rate assumed."
            },
            {
                "supplier_id": "SUP-03",
                "supplier_name": "Rockman Industries (Aurangabad)",
                "location": "Aurangabad, MH",
                "lead_time_weeks": 16,
                "quoted_total_inr": 1442.0,
                "material_and_bop_inr": 836.0,
                "conversion_and_oh_inr": 398.0,
                "tooling_amort_inr": 34.0,
                "commercial_margin_pkg_inr": 174.0,
                "supplier_notes": "Includes 14.5% commercial margin + unrecovered biscuit scrap; quotes full die cost over 3-year amortization."
            }
        ]
    },
    {
        "id": "scorpion-forged-steering-arm",
        "part_number": "MM-Z101-2218-STR-R02",
        "part_name": "Front Axle Forged Steering Arm (4WD)",
        "vehicle_program": "Scorpio-N / Thar Roxx 4x4",
        "division": "Auto Sector — Body-on-Frame SUV",
        "commodity": "Forging",
        "cluster_id": "nashik",
        "material_code": "42CrMo4",
        "annual_volume": 95000,
        "program_years": 5,
        "batch_size": 4000,
        "target_weight_kg": 1.86,
        "rfq_id": "RFQ-MM-2026-8903",
        "drawing_revision": "REV 02",
        "blueprint_style": "forging_arm",
        "drawing_summary": (
            "Closed-die hot forged 42CrMo4 (EN19) steering arm, 215 x 78 x 54 mm, net machined mass 1.86 kg, "
            "tapered tie-rod bore 1:10 taper Ø18.40 ±0.03 (Ra 1.6), 3x Ø14.5 mounting holes (⌖ Ø0.08 A B), "
            "quench & temper to 28-32 HRC, 100% MPI (Magnetic Particle Inspection) crack test, zinc-flake Geomet coating."
        ),
        "baseline_seed": {
            "net_weight_kg": 1.86,
            "scrap_pct": 21.0,
            "tooling_cost_inr": 4200000.0,
            "rejection_pct": 1.5,
            "bought_out_components": [
                {"name": "Zinc-Flake Geomet 321 Dip-Spin Coating (Job Work)", "qty": 1, "unit_cost_inr": 22.0}
            ],
            "operations": [
                {"op_no": "OP10", "name": "Billet Shearing & Induction Heating (1180°C)", "machine_code": "INDUCTION_HEATER", "cycle_time_sec": 18, "cavities": 1, "operators": 0.5, "setup_time_min": 25, "rationale": "Continuous induction coil feeds 2.35 kg cropped billets."},
                {"op_no": "OP20", "name": "Closed-Die Hot Forging + Hot Trim", "machine_code": "FORGE_PRESS_1600T", "cycle_time_sec": 24, "cavities": 1, "operators": 1.5, "setup_time_min": 75, "rationale": "Plan area fits cleanly on 1600T mechanical forging press (no 2500T needed)."},
                {"op_no": "OP30", "name": "Isothermal Quench & Temper (28-32 HRC)", "machine_code": "HEAT_TREAT_BATCH", "cycle_time_sec": 12, "cavities": 8, "operators": 0.25, "setup_time_min": 20, "rationale": "Continuous mesh-belt furnace; 8-part equivalent throughput per cycle."},
                {"op_no": "OP40", "name": "4-Axis HMC Milling & Taper Reaming", "machine_code": "CNC_HMC_4AXIS", "cycle_time_sec": 118, "cavities": 2, "operators": 0.5, "setup_time_min": 55, "rationale": "Dual-fixture tombstones machine 2 parts per pallet index."},
                {"op_no": "OP50", "name": "100% MPI Crack Inspection & Taper Gauge", "machine_code": "LEAK_CMM_TEST", "cycle_time_sec": 26, "cavities": 1, "operators": 1.0, "setup_time_min": 15, "rationale": "Safety-critical steering component requires 100% wet fluorescent MPI."}
            ]
        },
        "supplier_quotes": [
            {
                "supplier_id": "SUP-04",
                "supplier_name": "Bharat Forge Auto Components (Pune)",
                "location": "Mundhwa, Pune",
                "lead_time_weeks": 10,
                "quoted_total_inr": 612.0,
                "material_and_bop_inr": 318.0,
                "conversion_and_oh_inr": 198.0,
                "tooling_amort_inr": 12.0,
                "commercial_margin_pkg_inr": 84.0,
                "supplier_notes": "Quoted on 2500T press line; assumes 28% flash/tong-hold scrap and single-part CNC clamping."
            },
            {
                "supplier_id": "SUP-05",
                "supplier_name": "Mahindra CIE Forgings (Chakan)",
                "location": "Chakan, Pune",
                "lead_time_weeks": 9,
                "quoted_total_inr": 546.0,
                "material_and_bop_inr": 294.0,
                "conversion_and_oh_inr": 171.0,
                "tooling_amort_inr": 10.0,
                "commercial_margin_pkg_inr": 71.0,
                "supplier_notes": "1600T press allocated; aligned steel index; slightly elevated MPI + machining cycle."
            },
            {
                "supplier_id": "SUP-06",
                "supplier_name": "Kalyani Technoforge (Nashik)",
                "location": "Nashik, MH",
                "lead_time_weeks": 11,
                "quoted_total_inr": 579.0,
                "material_and_bop_inr": 305.0,
                "conversion_and_oh_inr": 186.0,
                "tooling_amort_inr": 11.0,
                "commercial_margin_pkg_inr": 77.0,
                "supplier_notes": "Includes extra rough-turning allowance and 12% commercial margin."
            }
        ]
    },
    {
        "id": "be6e-battery-crossmember",
        "part_number": "MM-BE6E-5402-XMB-R03",
        "part_name": "EV Battery Pack Side-Impact Cross-Member",
        "vehicle_program": "BE 6e / INGLO Battery Pack Structure",
        "division": "Auto Sector — EV Body & Battery",
        "commodity": "Sheet Metal & Fabrication",
        "cluster_id": "chakan_pune",
        "material_code": "HSLA_340",
        "annual_volume": 84000,
        "program_years": 5,
        "batch_size": 3500,
        "target_weight_kg": 3.85,
        "rfq_id": "RFQ-MM-2026-9012",
        "drawing_revision": "REV 03",
        "blueprint_style": "sheet_metal_beam",
        "drawing_summary": (
            "Hat-section crash cross-member in HSLA 340 / DP590 2.0 mm steel sheet, length 1140 x 92 x 68 mm, "
            "net mass 3.85 kg, 2x welded end mounting brackets (2.5 mm), 6x M8 projection weld nuts, "
            "18x intermittent robotic MIG welds (40 mm leg, AWS D1.3), full automotive CED E-Coat (22-28 micron, 720h NSS)."
        ),
        "baseline_seed": {
            "net_weight_kg": 3.85,
            "scrap_pct": 16.0,
            "tooling_cost_inr": 8400000.0,
            "rejection_pct": 1.2,
            "bought_out_components": [
                {"name": "M8 Class 10 Projection Weld Nuts", "qty": 6, "unit_cost_inr": 3.2},
                {"name": "Laser-Cut End Mounting Brackets (Pair)", "qty": 2, "unit_cost_inr": 34.0}
            ],
            "operations": [
                {"op_no": "OP10", "name": "Coil Blanking & 5-Stage Progressive Stamping", "machine_code": "STAMP_PRESS_800T", "cycle_time_sec": 6.5, "cavities": 1, "operators": 1.0, "setup_time_min": 60, "rationale": "800T transfer press runs 9.2 SPM for 1140 mm DP590 hat channel."},
                {"op_no": "OP20", "name": "Projection Nut Welding (6x M8)", "machine_code": "TRIM_PRESS_60T", "cycle_time_sec": 22, "cavities": 1, "operators": 1.0, "setup_time_min": 20, "rationale": "Multi-head resistance welder with poka-yoke nut feeder."},
                {"op_no": "OP30", "name": "Robotic MIG Welding of End Brackets", "machine_code": "ROBOTIC_MIG", "cycle_time_sec": 74, "cavities": 1, "operators": 0.5, "setup_time_min": 30, "rationale": "Dual-station rotary jig; 18 stitch welds @ 12 mm/s + indexing."},
                {"op_no": "OP40", "name": "CED / E-Coat Corrosion Protection (720h NSS)", "machine_code": "ECOAT_LINE", "cycle_time_sec": 28, "cavities": 2, "operators": 0.5, "setup_time_min": 15, "rationale": "Conveyorized hang-rack processes 2 beams per hanger bar."}
            ]
        },
        "supplier_quotes": [
            {
                "supplier_id": "SUP-07",
                "supplier_name": "JBM Auto Chassis Systems (Chakan)",
                "location": "Chakan, Pune",
                "lead_time_weeks": 14,
                "quoted_total_inr": 818.0,
                "material_and_bop_inr": 518.0,
                "conversion_and_oh_inr": 176.0,
                "tooling_amort_inr": 28.0,
                "commercial_margin_pkg_inr": 96.0,
                "supplier_notes": "Assumes 24% coil nesting scrap and manual weld rework buffer."
            },
            {
                "supplier_id": "SUP-08",
                "supplier_name": "Gestamp Automotive India (Pune)",
                "location": "Chakan, Pune",
                "lead_time_weeks": 12,
                "quoted_total_inr": 768.0,
                "material_and_bop_inr": 484.0,
                "conversion_and_oh_inr": 162.0,
                "tooling_amort_inr": 24.0,
                "commercial_margin_pkg_inr": 98.0,
                "supplier_notes": "Automated coil feed; high corporate SG&A allocation (11%)."
            },
            {
                "supplier_id": "SUP-09",
                "supplier_name": "Badve Engineering Stampings",
                "location": "Ranjangaon, Pune",
                "lead_time_weeks": 10,
                "quoted_total_inr": 724.0,
                "material_and_bop_inr": 468.0,
                "conversion_and_oh_inr": 148.0,
                "tooling_amort_inr": 22.0,
                "commercial_margin_pkg_inr": 86.0,
                "supplier_notes": "Competitive stamping MHR; outsourced CED E-Coat adds ₹18/pc freight."
            }
        ]
    },
    {
        "id": "xuv700-adas-harness",
        "part_number": "MM-W601-7740-WHN-R05",
        "part_name": "Front Bumper ADAS Radar & USS Sensor Harness",
        "vehicle_program": "XUV700 / XUV 3XO ADAS Level-2",
        "division": "Auto Sector — E&E / ADAS",
        "commodity": "Wiring Harness",
        "cluster_id": "chennai_mrv",
        "material_code": "ETP_CU",
        "annual_volume": 110000,
        "program_years": 5,
        "batch_size": 5000,
        "target_weight_kg": 0.44,
        "rfq_id": "RFQ-MM-2026-9108",
        "drawing_revision": "REV 05",
        "blueprint_style": "wiring_harness",
        "drawing_summary": (
            "Front bumper ADAS wiring harness, 24 circuits (FLRY-B 0.35-0.75 mm² + 1x shielded CAN-FD twisted pair), "
            "total copper weight 0.44 kg, 1x 16-pin TE MQS sealed inline connector, 1x Bosch Radar 8-pin IP69K plug, "
            "4x Ultrasonic Sensor 3-pin sealed connectors, 2x ultrasonic splices, corrugated PP slit loom + PVC harness tape, 100% continuity & clip-check."
        ),
        "baseline_seed": {
            "net_weight_kg": 0.44,
            "scrap_pct": 6.0,
            "tooling_cost_inr": 1950000.0,
            "rejection_pct": 0.8,
            "bought_out_components": [
                {"name": "TE Connectivity 16-Pin Sealed Inline Header + Seals", "qty": 1, "unit_cost_inr": 168.0},
                {"name": "Bosch Front Radar 8-Pin IP69K Connector Kit", "qty": 1, "unit_cost_inr": 142.0},
                {"name": "USS 3-Pin Sealed Sensor Plugs + CPA Locks", "qty": 4, "unit_cost_inr": 36.0},
                {"name": "Corrugated PP Conduit, Grommets, Clips & Tesa Tape", "qty": 1, "unit_cost_inr": 78.0}
            ],
            "operations": [
                {"op_no": "OP10", "name": "Automated Wire Cut, Strip, Seal & Terminal Crimp", "machine_code": "KOMAX_CUT_CRIMP", "cycle_time_sec": 78, "cavities": 1, "operators": 0.5, "setup_time_min": 25, "rationale": "24 leads @ 3.25s/lead average on Komax Alpha 550."},
                {"op_no": "OP20", "name": "CAN-FD Twisting & Ultrasonic Wire Splicing", "machine_code": "ULTRASONIC_SPLICE", "cycle_time_sec": 44, "cavities": 1, "operators": 1.0, "setup_time_min": 15, "rationale": "2x power/ground ultrasonic welds + heat-shrink dual-wall seal."},
                {"op_no": "OP30", "name": "Harness Formboard Routing, Conduit & Taping", "machine_code": "HARNESS_BOARD", "cycle_time_sec": 295, "cavities": 1, "operators": 2.0, "setup_time_min": 10, "rationale": "Manual sub-assembly insertion, branching, taping, and clip mounting."},
                {"op_no": "OP40", "name": "100% Automated Continuity, Hi-Pot & Clip Checker", "machine_code": "LEAK_CMM_TEST", "cycle_time_sec": 48, "cavities": 1, "operators": 1.0, "setup_time_min": 10, "rationale": "Pneumatic test board validates pinout, seal presence, and CAN impedance."}
            ]
        },
        "supplier_quotes": [
            {
                "supplier_id": "SUP-10",
                "supplier_name": "Samvardhana Motherson Wiring (Chennai)",
                "location": "Oragadam, Chennai",
                "lead_time_weeks": 10,
                "quoted_total_inr": 1465.0,
                "material_and_bop_inr": 1045.0,
                "conversion_and_oh_inr": 254.0,
                "tooling_amort_inr": 8.0,
                "commercial_margin_pkg_inr": 158.0,
                "supplier_notes": "Includes 14% markup on imported TE/Bosch connectors + 420s manual board time."
            },
            {
                "supplier_id": "SUP-11",
                "supplier_name": "Yazaki India Wiring Systems (Pune)",
                "location": "Chakan, Pune",
                "lead_time_weeks": 12,
                "quoted_total_inr": 1398.0,
                "material_and_bop_inr": 1012.0,
                "conversion_and_oh_inr": 236.0,
                "tooling_amort_inr": 6.0,
                "commercial_margin_pkg_inr": 144.0,
                "supplier_notes": "Standard connector pricing; quoted higher Chennai-to-Pune transit + 11.5% margin."
            },
            {
                "supplier_id": "SUP-12",
                "supplier_name": "Minda Corporation (Spark Minda)",
                "location": "Chennai, TN",
                "lead_time_weeks": 9,
                "quoted_total_inr": 1318.0,
                "material_and_bop_inr": 974.0,
                "conversion_and_oh_inr": 208.0,
                "tooling_amort_inr": 5.0,
                "commercial_margin_pkg_inr": 131.0,
                "supplier_notes": "Localized connector sourcing proposed; closest to should-cost benchmark."
            }
        ]
    },
    {
        "id": "inglo-800v-inverter-busbar",
        "part_number": "MM-INGLO-800V-BSB-R01",
        "part_name": "800V SiC Inverter Laminated Copper Busbar + Overmold",
        "vehicle_program": "INGLO 800V EV Powertrain (Next-Gen Beyond LevelPlane Scope)",
        "division": "Auto Sector — EV Power Electronics",
        "commodity": "EV Power Electronics (Hybrid Copper + Polymer)",
        "cluster_id": "chennai_mrv",
        "material_code": "ETP_CU",
        "annual_volume": 65000,
        "program_years": 5,
        "batch_size": 2500,
        "target_weight_kg": 0.62,
        "rfq_id": "RFQ-MM-2026-9299",
        "drawing_revision": "REV 01 (NPD)",
        "blueprint_style": "ev_busbar",
        "drawing_summary": (
            "3-phase 800V DC-Link & AC Busbar assembly: 2.5 mm ETP Copper C11000 stamped conductors (0.62 kg Cu) "
            "with 3-micron matte Tin plating, insert-overmolded in UL94 V-0 PPS-GF40 high-voltage resin (0.28 kg), "
            "6x M6 captive stainless nuts, creepage >= 12 mm, 4.5 kV DC Hi-Pot & Partial Discharge test."
        ),
        "baseline_seed": {
            "net_weight_kg": 0.62,
            "scrap_pct": 18.0,
            "tooling_cost_inr": 7600000.0,
            "rejection_pct": 1.6,
            "bought_out_components": [
                {"name": "PPS-GF40 Overmold Resin Shot (0.28 kg + 8% runner)", "qty": 0.302, "unit_cost_inr": 485.0},
                {"name": "Electrolytic Matte Tin Plating (3 micron Selective)", "qty": 1, "unit_cost_inr": 38.0},
                {"name": "M6 A2-70 Stainless Steel Captive Nuts", "qty": 6, "unit_cost_inr": 6.5}
            ],
            "operations": [
                {"op_no": "OP10", "name": "High-Speed Servo Stamping & 3D Forming of Cu Busbars", "machine_code": "BUSBAR_STAMP_160T", "cycle_time_sec": 12, "cavities": 1, "operators": 0.5, "setup_time_min": 45, "rationale": "3 copper phases stamped & bent in progressive servo die."},
                {"op_no": "OP20", "name": "350T Rotary Insert Overmolding (PPS-GF40)", "machine_code": "INJ_MOLD_350T", "cycle_time_sec": 58, "cavities": 2, "operators": 1.0, "setup_time_min": 65, "rationale": "2-cavity rotary table allows operator loading of copper inserts in parallel."},
                {"op_no": "OP30", "name": "Laser Deflashing & Terminal Coplanarity Check", "machine_code": "CNC_VMC_3AXIS", "cycle_time_sec": 24, "cavities": 1, "operators": 0.5, "setup_time_min": 20, "rationale": "Ensures ±0.15 mm terminal coplanarity for SiC IGBT laser welding."},
                {"op_no": "OP40", "name": "4.5 kV DC Hi-Pot & Partial Discharge EOL Test", "machine_code": "LEAK_CMM_TEST", "cycle_time_sec": 32, "cavities": 1, "operators": 1.0, "setup_time_min": 15, "rationale": "Mandatory 800V automotive HV dielectric verification."}
            ]
        },
        "supplier_quotes": [
            {
                "supplier_id": "SUP-13",
                "supplier_name": "Rogers / Imported Tier-1 HV Busbar (China/EU)",
                "location": "Import (CIF Chennai)",
                "lead_time_weeks": 18,
                "quoted_total_inr": 1580.0,
                "material_and_bop_inr": 995.0,
                "conversion_and_oh_inr": 325.0,
                "tooling_amort_inr": 42.0,
                "commercial_margin_pkg_inr": 218.0,
                "supplier_notes": "Import tariff + 18% EV novelty margin + single-cavity overmold tooling."
            },
            {
                "supplier_id": "SUP-14",
                "supplier_name": "Sona Comstar / Local EV Interconnect",
                "location": "Chennai, TN",
                "lead_time_weeks": 12,
                "quoted_total_inr": 1295.0,
                "material_and_bop_inr": 885.0,
                "conversion_and_oh_inr": 238.0,
                "tooling_amort_inr": 28.0,
                "commercial_margin_pkg_inr": 144.0,
                "supplier_notes": "Localized stamping & PPS overmolding; inflated copper scrap (26%) and resin price."
            },
            {
                "supplier_id": "SUP-15",
                "supplier_name": "Lucas-TVS EV Power Systems",
                "location": "Padi, Chennai",
                "lead_time_weeks": 11,
                "quoted_total_inr": 1192.0,
                "material_and_bop_inr": 842.0,
                "conversion_and_oh_inr": 206.0,
                "tooling_amort_inr": 24.0,
                "commercial_margin_pkg_inr": 120.0,
                "supplier_notes": "2-cavity rotary overmolding; strong localization candidate within +7% of ZBC."
            }
        ]
    }
]


def get_part_by_id(part_id: str) -> Dict[str, Any] | None:
    for p in SAMPLE_PARTS:
        if p["id"] == part_id:
            return p
    return None
