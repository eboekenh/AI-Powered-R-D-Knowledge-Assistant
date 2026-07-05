"""
Generates 20 fictional but realistic chemical R&D experiment reports as
Markdown files inside data/reports/.

This script is the single source of truth for the demo corpus used by the
RAG pipeline. Re-run it any time to regenerate the report files:

    python data/generate_reports.py
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")


@dataclass
class Report:
    report_id: str
    project_name: str
    category: str
    objective: str
    ingredients: list[tuple[str, str, str]]  # (name, concentration, role)
    process_parameters: list[str]
    results: list[str]
    conclusions: str
    keywords: list[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        ingredients_table = "\n".join(
            f"| {name} | {conc} | {role} |" for name, conc, role in self.ingredients
        )
        process_list = "\n".join(f"- {p}" for p in self.process_parameters)
        results_list = "\n".join(f"- {r}" for r in self.results)
        keywords_line = ", ".join(self.keywords)

        return f"""# Report {self.report_id}: {self.project_name}

**Report ID:** {self.report_id}
**Category:** {self.category}
**Keywords:** {keywords_line}

## Objective

{self.objective}

## Ingredients & Formulation

| Ingredient | Concentration | Role |
|---|---|---|
{ingredients_table}

## Process Parameters

{process_list}

## Experiment Results

{results_list}

## Conclusions

{self.conclusions}
"""


REPORTS: list[Report] = [
    Report(
        report_id="RD-2023-001",
        project_name="Heavy-Duty Liquid Laundry Detergent – Foam Stability Optimization",
        category="Detergents",
        objective=(
            "Improve foam stability and longevity of a heavy-duty liquid laundry "
            "detergent aimed at hand-wash markets, without compromising cleaning "
            "performance or viscosity."
        ),
        ingredients=[
            ("Sodium Laureth Sulfate (SLES)", "12%", "Primary surfactant"),
            ("Cocamidopropyl Betaine", "4%", "Foam booster / mildness"),
            ("Lauramide DEA", "2%", "Foam stabilizer"),
            ("Sodium Chloride", "1%", "Viscosity modifier"),
            ("Citric Acid", "0.3%", "pH adjuster"),
            ("Water", "balance", "Solvent"),
        ],
        process_parameters=[
            "Mixing temperature: 45°C",
            "Agitation speed: 300 rpm",
            "Target pH: 7.5–8.0",
        ],
        results=[
            "Foam height at 5 min: 220 mm vs 150 mm baseline (Ross-Miles method)",
            "Foam half-life: 8.5 minutes vs 5.2 minutes baseline",
            "Viscosity: 450 cP (within spec, unchanged from baseline)",
        ],
        conclusions=(
            "Increasing Cocamidopropyl Betaine to 4% and introducing 2% Lauramide DEA "
            "improved foam stability by approximately 45% relative to baseline without "
            "negatively affecting viscosity or cleaning performance. Recommended as the "
            "new baseline formulation for hand-wash liquid detergents targeting high "
            "foam stability."
        ),
        keywords=["foam stability", "surfactant", "liquid detergent", "hand-wash"],
    ),
    Report(
        report_id="RD-2023-002",
        project_name="Enzyme Stability in Compact Powder Detergent",
        category="Detergents",
        objective=(
            "Evaluate protease and amylase enzyme stability under accelerated storage "
            "conditions to improve shelf life in humid export markets."
        ),
        ingredients=[
            ("Linear Alkylbenzene Sulfonate (LAS)", "15%", "Primary surfactant"),
            ("Sodium Carbonate", "20%", "Builder"),
            ("Zeolite 4A", "25%", "Builder / water softener"),
            ("Protease Enzyme (encapsulated)", "0.8%", "Stain removal"),
            ("Amylase Enzyme (encapsulated)", "0.5%", "Starch stain removal"),
            ("Sodium Sulfate", "balance", "Filler"),
        ],
        process_parameters=[
            "Granulation temperature: 60°C",
            "Final moisture content: 5%",
            "Enzyme encapsulation coating applied prior to blending",
        ],
        results=[
            "Enzyme activity retained: 92% after 4 weeks at 40°C / 70% RH with encapsulation",
            "Enzyme activity retained without encapsulation: only 61% under identical conditions",
            "No caking or clumping observed in encapsulated batches",
        ],
        conclusions=(
            "Enzyme encapsulation is critical for maintaining catalytic activity in "
            "humid climates. Encapsulated enzyme systems are recommended for all export "
            "formulations destined for tropical or high-humidity markets."
        ),
        keywords=["enzyme stability", "powder detergent", "shelf life", "encapsulation"],
    ),
    Report(
        report_id="RD-2023-003",
        project_name="Low-Viscosity Concentrate for Dishwashing Liquid",
        category="Detergents",
        objective=(
            "Develop a low-viscosity concentrated dishwashing liquid compatible with "
            "automated dosing pumps used in industrial kitchens."
        ),
        ingredients=[
            ("SLES", "12%", "Primary surfactant"),
            ("Cocamide MEA", "1.5%", "Foam stabilizer"),
            ("Cocamidopropyl Betaine", "3%", "Secondary surfactant"),
            ("Magnesium Chloride", "0.5%", "Viscosity-lowering electrolyte"),
            ("Sodium Chloride", "0.2%", "Minor viscosity modifier"),
            ("Fragrance / Dye", "trace", "Aesthetics"),
        ],
        process_parameters=[
            "Shear mixing speed: 500 rpm",
            "Mixing temperature: 40°C",
            "Viscosity measured via Brookfield spindle 2 at 20 rpm",
        ],
        results=[
            "Viscosity reduced from 800 cP to 180 cP by replacing NaCl with MgCl2 as the primary electrolyte",
            "Foam performance retained at 85% of baseline formulation",
            "Dosing pump compatibility confirmed at target viscosity range (150–250 cP)",
        ],
        conclusions=(
            "Magnesium chloride is an effective substitute for sodium chloride as a "
            "viscosity-lowering agent, giving fine control over concentrate viscosity "
            "for pump-dispensed products with only a modest foam trade-off."
        ),
        keywords=["viscosity", "dishwashing liquid", "electrolyte", "dosing pump"],
    ),
    Report(
        report_id="RD-2023-004",
        project_name="pH-Stable Formulation for Sensitive Skin Liquid Detergent",
        category="Detergents",
        objective=(
            "Formulate a mild liquid detergent that maintains a skin-neutral pH range "
            "of 6.0–6.5 over a 12-month shelf life."
        ),
        ingredients=[
            ("Sodium Cocoyl Isethionate", "8%", "Mild primary surfactant"),
            ("Cocamidopropyl Betaine", "5%", "Secondary surfactant"),
            ("Citric Acid Buffer", "0.4%", "pH buffering"),
            ("Sodium Citrate", "0.3%", "pH buffering"),
            ("Glycerin", "2%", "Humectant / mildness"),
        ],
        process_parameters=[
            "pH titration performed post-blending",
            "Stability chamber conditions: 25°C/60% RH and 40°C/75% RH (accelerated)",
        ],
        results=[
            "pH drift of only 0.15 units after 6 months accelerated storage (~18 months real-time equivalent)",
            "Foam stability moderate at 150 mm/5 min (Ross-Miles), lower than standard formulas",
            "No phase separation observed",
        ],
        conclusions=(
            "The citrate buffer system achieved excellent long-term pH stability at low "
            "pH (6.0–6.5), suitable for sensitive-skin product claims. Foam stability is "
            "acceptable but lower than standard detergents; this trade-off should be "
            "documented for marketing claims."
        ),
        keywords=["pH stability", "sensitive skin", "buffer", "shelf life"],
    ),
    Report(
        report_id="RD-2023-005",
        project_name="Scratch-Resistant Automotive Clear Coat",
        category="Coatings",
        objective=(
            "Increase scratch and mar resistance of an automotive clear coat without "
            "reducing gloss or optical clarity."
        ),
        ingredients=[
            ("Acrylic Polyol Resin", "45%", "Base resin"),
            ("Hexamethylene Diisocyanate (HDI) Crosslinker", "15%", "Crosslinker"),
            ("Nano-Silica Additive", "3%", "Scratch resistance enhancer"),
            ("UV Stabilizer", "1%", "Weathering protection"),
            ("Solvent Blend", "balance", "Application viscosity control"),
        ],
        process_parameters=[
            "Cure schedule: 80°C for 30 minutes",
            "Nano-silica dispersed via high-shear mixing for 20 minutes prior to letdown",
        ],
        results=[
            "Scratch resistance (crockmeter test, 500 g load): gloss retention improved from 60% to 92% with 3% nano-silica",
            "60° gloss maintained at 88 GU (no significant change vs control)",
            "Haze increased noticeably above 4% nano-silica loading",
        ],
        conclusions=(
            "Nano-silica at 3% loading significantly improves scratch and mar resistance "
            "of automotive clear coats with no gloss penalty. The recommended additive "
            "window is 2–3% loading to avoid haze formation above 4%."
        ),
        keywords=["scratch resistance", "clear coat", "nano-silica", "automotive coating"],
    ),
    Report(
        report_id="RD-2023-006",
        project_name="UV-Resistant Exterior Wood Coating",
        category="Coatings",
        objective=(
            "Improve UV and weathering resistance of an exterior wood stain coating "
            "for extended outdoor durability."
        ),
        ingredients=[
            ("Acrylic-Urethane Hybrid Resin", "40%", "Base resin"),
            ("HALS UV Stabilizer", "2%", "Light stabilization"),
            ("Benzotriazole UV Absorber", "1.5%", "UV absorption"),
            ("Iron Oxide Pigment", "5%", "Color / UV blocking"),
            ("Solvent Blend", "balance", "Application viscosity control"),
        ],
        process_parameters=[
            "Accelerated weathering: QUV chamber, 1000 hours",
            "Color measured via spectrophotometer (CIE Delta E)",
        ],
        results=[
            "Color change (Delta E) after 1000h QUV: 2.1 vs 6.5 for control",
            "Chalking rating: 8/10 vs 4/10 for control (ASTM D4214)",
        ],
        conclusions=(
            "The combined HALS + benzotriazole UV stabilizer package roughly doubles "
            "effective UV lifetime versus the control formulation. This package is "
            "recommended as the standard stabilizer system for exterior wood coating lines."
        ),
        keywords=["UV resistance", "weathering", "wood coating", "stabilizer"],
    ),
    Report(
        report_id="RD-2023-007",
        project_name="Viscosity Control for Spray-Applied Industrial Coating",
        category="Coatings",
        objective=(
            "Reduce and stabilize viscosity variation for airless spray application "
            "across a seasonal temperature range (10–40°C)."
        ),
        ingredients=[
            ("Alkyd Resin", "50%", "Base resin"),
            ("Bentonite Clay Thickener", "0.3%", "Rheology modifier (reduced)"),
            ("Associative Thickener (HEUR)", "0.5%", "Rheology modifier"),
            ("Coalescent", "3%", "Film formation aid"),
            ("Solvent Blend", "balance", "Application viscosity control"),
        ],
        process_parameters=[
            "Viscosity measured via Brookfield viscometer at 10°C, 25°C, and 40°C",
        ],
        results=[
            "Viscosity variance across the temperature range reduced from 45% to 12% using HEUR thickener vs bentonite clay alone",
            "Sag resistance maintained at target film build (75 microns)",
        ],
        conclusions=(
            "HEUR associative thickeners provide markedly superior viscosity stability "
            "across temperature compared to traditional bentonite clay for spray-applied "
            "coatings. HEUR is identified as the key viscosity-stabilizing ingredient for "
            "this application."
        ),
        keywords=["viscosity", "spray coating", "thickener", "rheology"],
    ),
    Report(
        report_id="RD-2023-008",
        project_name="High-Gloss Low-VOC Interior Coating",
        category="Coatings",
        objective=(
            "Develop a low-VOC interior paint that maintains high gloss and washability "
            "for regulatory compliance in the EU market."
        ),
        ingredients=[
            ("Acrylic Latex", "42%", "Base resin"),
            ("Low-VOC Coalescent", "2%", "Film formation aid"),
            ("Titanium Dioxide (TiO2)", "18%", "Opacifying pigment"),
            ("Defoamer", "0.3%", "Foam control"),
            ("Biocide", "0.2%", "Preservative"),
        ],
        process_parameters=[
            "VOC content measured per ASTM D2369",
            "Scrub resistance measured per ASTM D2486",
        ],
        results=[
            "VOC reduced to 45 g/L from 120 g/L baseline",
            "Gloss (60°) maintained at 85 GU",
            "Scrub resistance exceeded 2000 cycles before failure",
        ],
        conclusions=(
            "The low-VOC coalescent achieves regulatory compliance without sacrificing "
            "gloss or washability. Formulation approved for EU low-VOC labeling requirements."
        ),
        keywords=["low VOC", "interior coating", "gloss", "washability"],
    ),
    Report(
        report_id="RD-2023-009",
        project_name="High-Strength Structural Epoxy Adhesive",
        category="Adhesives",
        objective=(
            "Increase lap shear bond strength on aluminum substrates for automotive "
            "structural bonding applications."
        ),
        ingredients=[
            ("Bisphenol-A Epoxy Resin", "55%", "Base resin"),
            ("Dicyandiamide Curing Agent", "6%", "Latent curing agent"),
            ("Core-Shell Rubber Toughener", "8%", "Impact toughness"),
            ("Silica Filler", "15%", "Reinforcement / rheology"),
            ("Accelerator", "1%", "Cure acceleration"),
        ],
        process_parameters=[
            "Cure schedule: 150°C for 30 minutes",
            "Lap shear tested per ASTM D1002",
        ],
        results=[
            "Lap shear strength improved from 22 MPa to 31 MPa with 8% core-shell rubber toughener",
            "T-peel strength improved by 60% relative to untoughened control",
        ],
        conclusions=(
            "Core-shell rubber toughening at 8% loading provides the best balance of "
            "strength and toughness for crash-durable structural bonds in automotive "
            "aluminum applications."
        ),
        keywords=["bond strength", "structural adhesive", "epoxy", "toughener"],
    ),
    Report(
        report_id="RD-2023-010",
        project_name="Thermally Stable Adhesive for Electronics Assembly",
        category="Adhesives",
        objective=(
            "Develop an adhesive that maintains bond strength after prolonged exposure "
            "to 150°C for under-hood automotive electronics assembly."
        ),
        ingredients=[
            ("Silicone-Modified Epoxy", "60%", "Base resin"),
            ("Alumina Filler", "20%", "Thermal conductivity enhancer"),
            ("Anhydride Curing Agent", "12%", "Cross-linking agent"),
            ("Adhesion Promoter", "1%", "Substrate adhesion"),
        ],
        process_parameters=[
            "Thermal aging: 500 hours at 150°C",
            "Lap shear retested per ASTM D1002 after aging",
        ],
        results=[
            "Bond strength retention: 88% after 500h/150°C vs 52% for standard epoxy control",
            "Thermal conductivity measured at 1.2 W/mK",
        ],
        conclusions=(
            "The silicone-modified epoxy with alumina filler is recommended for "
            "high-temperature electronic assembly applications, retaining most of its "
            "bond strength after prolonged thermal aging where standard epoxies degrade significantly."
        ),
        keywords=["thermal stability", "electronics adhesive", "high temperature", "epoxy"],
    ),
    Report(
        report_id="RD-2023-011",
        project_name="Fast-Cure Pressure Sensitive Adhesive for Labels",
        category="Adhesives",
        objective=(
            "Reduce cure/dry time of an acrylic pressure-sensitive adhesive (PSA) while "
            "maintaining peel adhesion for high-speed label converting lines."
        ),
        ingredients=[
            ("Acrylic Emulsion PSA", "65%", "Base polymer"),
            ("Tackifier Resin", "8%", "Adhesion enhancer"),
            ("Aziridine Crosslinker", "0.5%", "Cohesive strength"),
            ("Coalescent", "2%", "Film formation aid"),
        ],
        process_parameters=[
            "Drying temperature: 110°C",
            "Line speed tested up to 300 m/min",
        ],
        results=[
            "Dry time reduced by 25% with adjusted tackifier ratio",
            "Peel adhesion maintained at 18 N/25mm (180° peel)",
            "Shear resistance held for 48+ hours (static shear test)",
        ],
        conclusions=(
            "The adjusted tackifier-to-polymer ratio enables faster converting line "
            "speeds without sacrificing peel or shear performance, supporting higher "
            "throughput label production."
        ),
        keywords=["pressure sensitive adhesive", "cure time", "peel adhesion", "labels"],
    ),
    Report(
        report_id="RD-2023-012",
        project_name="Low-Viscosity Cyanoacrylate for Porous Substrate Bonding",
        category="Adhesives",
        objective=(
            "Formulate a low-viscosity cyanoacrylate adhesive for fast capillary wicking "
            "into porous substrates such as wood and cork."
        ),
        ingredients=[
            ("Ethyl Cyanoacrylate", "92%", "Base monomer"),
            ("PMMA Thickener", "2%", "Viscosity modifier (reduced)"),
            ("Stabilizer", "0.5%", "Shelf-life stabilizer"),
            ("Plasticizer", "3%", "Flexibility"),
        ],
        process_parameters=[
            "Viscosity measured via cone-plate viscometer",
            "Fixture time measured on porous pine substrate",
        ],
        results=[
            "Viscosity reduced to 3 cP from 25 cP baseline by lowering PMMA thickener content",
            "Bond strength on porous wood: 8.5 MPa",
            "Fixture time: 15 seconds",
        ],
        conclusions=(
            "Reduced PMMA thickener content achieves the low viscosity needed for "
            "capillary wicking bonding of porous substrates, without significantly "
            "compromising bond strength."
        ),
        keywords=["viscosity", "cyanoacrylate", "porous substrate", "wicking"],
    ),
    Report(
        report_id="RD-2023-013",
        project_name="Rich Foam Sulfate-Free Shampoo",
        category="Personal Care",
        objective=(
            "Achieve rich, stable foam in a sulfate-free shampoo formulation targeted "
            "at the sensitive-scalp consumer segment."
        ),
        ingredients=[
            ("Sodium Cocoyl Isethionate (SCI)", "10%", "Primary mild surfactant"),
            ("Cocamidopropyl Betaine", "6%", "Foam booster"),
            ("Coco-Glucoside", "3%", "Secondary mild surfactant"),
            ("Panthenol", "0.5%", "Conditioning agent"),
            ("Citric Acid", "to pH 5.5", "pH adjuster"),
        ],
        process_parameters=[
            "Hot process blending at 65°C, then cooled to room temperature",
            "Foam measured via Ross-Miles method",
        ],
        results=[
            "Foam volume: 180 mL vs 110 mL for typical sulfate-free control",
            "Foam stability: 85% retained at 5 minutes",
        ],
        conclusions=(
            "The SCI + betaine + coco-glucoside blend closes most of the foam-performance "
            "gap versus sulfate-based shampoos. Recommended surfactant ratio is 10:6:3 "
            "for sulfate-free formulations requiring high foam stability."
        ),
        keywords=["foam stability", "sulfate-free", "shampoo", "surfactant"],
    ),
    Report(
        report_id="RD-2023-014",
        project_name="Low-Viscosity Facial Cleansing Lotion",
        category="Personal Care",
        objective=(
            "Formulate a lightweight, low-viscosity facial cleanser optimized for easy "
            "pump dispensing."
        ),
        ingredients=[
            ("Decyl Glucoside", "8%", "Mild surfactant"),
            ("Polysorbate 20", "2%", "Solubilizer"),
            ("Glycerin", "4%", "Humectant"),
            ("Xanthan Gum", "0.1%", "Viscosity modifier (reduced)"),
            ("Water", "balance", "Solvent"),
        ],
        process_parameters=[
            "Cold process mixing",
            "Viscosity measured via Brookfield spindle 2",
        ],
        results=[
            "Viscosity reduced to 350 cP from 1200 cP by reducing xanthan gum to 0.1% and adjusting surfactant ratio",
            "Clarity and stability maintained over 6-month stability study",
            "No phase separation observed",
        ],
        conclusions=(
            "Reducing xanthan gum content combined with surfactant ratio tuning is an "
            "effective lever for achieving low-viscosity cleansers suitable for pump "
            "dispensing, with no stability trade-offs observed over 6 months."
        ),
        keywords=["viscosity", "facial cleanser", "xanthan gum", "pump dispensing"],
    ),
    Report(
        report_id="RD-2023-015",
        project_name="Skin-Neutral pH Moisturizing Cream",
        category="Personal Care",
        objective=(
            "Maintain skin-neutral pH (5.0–5.5) in a moisturizing cream over its shelf "
            "life while ensuring emulsion stability."
        ),
        ingredients=[
            ("Cetearyl Alcohol", "4%", "Emulsifier / thickener"),
            ("Glyceryl Stearate", "3%", "Emulsifier"),
            ("Shea Butter", "8%", "Emollient"),
            ("Lactic Acid Buffer", "0.3%", "pH buffering"),
            ("Phenoxyethanol", "0.8%", "Preservative"),
        ],
        process_parameters=[
            "Emulsification temperature: 75°C, pH adjusted post-cooling",
            "Real-time 12-month stability study",
        ],
        results=[
            "pH stable at 5.2 ± 0.1 over 12-month real-time study",
            "No phase separation observed",
            "Viscosity stable at 25,000 cP throughout study",
        ],
        conclusions=(
            "The lactic acid buffer system provides robust long-term pH control at "
            "skin-neutral range with excellent emulsion stability. Recommended for "
            "sensitive-skin product lines requiring both high stability and low pH."
        ),
        keywords=["pH stability", "moisturizing cream", "emulsion", "buffer"],
    ),
    Report(
        report_id="RD-2023-016",
        project_name="High Thermal Stability Sunscreen Emulsion",
        category="Personal Care",
        objective=(
            "Ensure a sunscreen emulsion remains stable and effective after exposure to "
            "high storage temperatures (up to 45°C), relevant to tropical and in-car storage conditions."
        ),
        ingredients=[
            ("Zinc Oxide (non-nano)", "12%", "UV filter"),
            ("Octocrylene", "5%", "UV filter"),
            ("C12-15 Alkyl Benzoate", "8%", "Emollient"),
            ("PEG-Free Emulsifier System", "4%", "Emulsification"),
            ("Thickener", "0.5%", "Texture / stability"),
        ],
        process_parameters=[
            "Stability testing: 45°C for 3 months",
            "Freeze-thaw cycling: 5 cycles",
        ],
        results=[
            "No phase separation or viscosity change after 45°C/3 months",
            "SPF retained 97% of initial value after thermal aging",
            "Formulation stable through all 5 freeze-thaw cycles",
        ],
        conclusions=(
            "The PEG-free emulsifier system combined with non-nano zinc oxide provides "
            "excellent thermal stability for sunscreens intended for tropical markets or "
            "products at risk of high-temperature storage."
        ),
        keywords=["thermal stability", "sunscreen", "emulsion", "high temperature"],
    ),
    Report(
        report_id="RD-2023-017",
        project_name="Thermally Stable Polymer Additive Package for Engineering Plastics",
        category="Specialty Chemicals",
        objective=(
            "Improve thermal stability of a polypropylene compound for under-hood "
            "automotive parts exposed to continuous 130°C service temperatures."
        ),
        ingredients=[
            ("Polypropylene Base Resin", "balance", "Base polymer"),
            ("Hindered Phenol Antioxidant", "0.3%", "Primary antioxidant"),
            ("Phosphite Secondary Antioxidant", "0.2%", "Processing stabilizer"),
            ("UV Stabilizer", "0.15%", "Light stabilization"),
            ("Talc Filler", "20%", "Reinforcement"),
        ],
        process_parameters=[
            "Oven aging: 130°C for 1000 hours",
            "Tensile testing per ASTM D638 before/after aging",
        ],
        results=[
            "Tensile strength retention: 90% after 1000h/130°C vs 55% for unstabilized resin",
            "Embrittlement time extended 3x versus unstabilized control",
        ],
        conclusions=(
            "The dual antioxidant package (phenolic + phosphite) at a combined 0.5% "
            "loading is recommended as the standard stabilizer system for high-temperature "
            "automotive polypropylene compounds."
        ),
        keywords=["thermal stability", "polypropylene", "antioxidant", "engineering plastics"],
    ),
    Report(
        report_id="RD-2023-018",
        project_name="Corrosion Inhibitor for Industrial Cooling Water Systems",
        category="Specialty Chemicals",
        objective=(
            "Develop an effective corrosion inhibitor package for carbon steel and "
            "copper components in closed-loop industrial cooling water systems."
        ),
        ingredients=[
            ("Molybdate-Based Inhibitor", "200 ppm", "Steel corrosion inhibitor"),
            ("Phosphonate (HEDP)", "50 ppm", "Scale / corrosion inhibitor"),
            ("Tolyltriazole (Azole)", "10 ppm", "Copper corrosion inhibitor"),
            ("Biocide", "20 ppm", "Microbial control"),
        ],
        process_parameters=[
            "Corrosion coupon testing over 90 days per NACE standard practice",
        ],
        results=[
            "Corrosion rate reduced to 0.8 mpy from 4.5 mpy untreated (carbon steel)",
            "Copper corrosion rate: 0.1 mpy (excellent protection)",
        ],
        conclusions=(
            "The molybdate/phosphonate/azole blend effectively controls mixed-metal "
            "corrosion in closed-loop cooling systems. Recommended dosing is 200/50/10 ppm respectively."
        ),
        keywords=["corrosion inhibitor", "cooling water", "carbon steel", "molybdate"],
    ),
    Report(
        report_id="RD-2023-019",
        project_name="Halogen-Free Flame Retardant for Cable Compounds",
        category="Specialty Chemicals",
        objective=(
            "Develop a halogen-free flame retardant EVA/PE cable compound meeting "
            "UL94 V-0 without sacrificing flexibility."
        ),
        ingredients=[
            ("EVA Copolymer Base", "balance", "Base polymer"),
            ("Aluminum Trihydrate (ATH)", "55%", "Flame retardant filler"),
            ("Magnesium Hydroxide (MDH)", "10%", "Flame retardant filler"),
            ("Silane Coupling Agent", "1.5%", "Filler/polymer adhesion"),
            ("Antioxidant", "0.3%", "Processing stabilizer"),
        ],
        process_parameters=[
            "Limiting Oxygen Index (LOI) testing",
            "UL94 vertical burn testing",
        ],
        results=[
            "LOI increased to 34% from 21% for base resin",
            "UL94 V-0 rating achieved at 65% total filler loading",
            "Elongation at break retained at 180%",
        ],
        conclusions=(
            "The ATH/MDH blend with silane coupling agent achieves a halogen-free V-0 "
            "flame rating while retaining acceptable flexibility for cable jacketing applications."
        ),
        keywords=["flame retardant", "cable compound", "halogen-free", "UL94"],
    ),
    Report(
        report_id="RD-2023-020",
        project_name="Catalyst Efficiency Improvement for Polyurethane Foam Production",
        category="Specialty Chemicals",
        objective=(
            "Improve catalyst efficiency and reduce VOC emissions in flexible "
            "polyurethane foam production."
        ),
        ingredients=[
            ("Polyol Blend", "balance", "Base polymer component"),
            ("Reduced-Emission Amine Catalyst", "0.25%", "Gelling/blowing catalyst"),
            ("Organotin Catalyst", "0.05%", "Gelling catalyst"),
            ("Surfactant", "1.2%", "Cell structure control"),
            ("Water (Blowing Agent)", "3.5%", "CO2 generation"),
        ],
        process_parameters=[
            "Foam rise profile measurement (cream time, rise time)",
            "VOC emission chamber testing",
        ],
        results=[
            "Cream time: 8 seconds; rise time: 95 seconds (optimized profile)",
            "VOC emissions reduced 40% vs standard amine catalyst",
            "Foam density and indentation load deflection (ILD) unaffected",
        ],
        conclusions=(
            "The reduced-emission amine catalyst at 0.25% loading maintains foam "
            "processing performance while cutting VOC emissions by 40%. Recommended "
            "for low-emission foam product lines."
        ),
        keywords=["catalyst efficiency", "polyurethane foam", "VOC emissions"],
    ),
]


def generate_reports() -> None:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    for report in REPORTS:
        file_path = os.path.join(REPORTS_DIR, f"{report.report_id}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report.to_markdown())
    print(f"Generated {len(REPORTS)} reports in {REPORTS_DIR}")


if __name__ == "__main__":
    generate_reports()
