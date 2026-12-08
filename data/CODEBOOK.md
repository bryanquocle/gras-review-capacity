# GRAS Notice Codebook (v1, approved by Bryan Nov 2 2026)

Source: FDA GRAS Notice Inventory, 1,360 notices (downloaded Nov 2 2026). Each notice gets **one class** (15 classes) plus **two flags**.

**Core rule:** Classify by what the ingredient *is and does in food*. How it is made goes in the `route` flag, not the class. The one exception is class 3, because precision-fermented proteins are the group the policy debate is about.

## Classes

| # | Class | Includes | Examples from the inventory |
|---|---|---|---|
| 1 | Enzyme preparations | Any enzyme sold for its catalytic activity, from any source | Phospholipase A2 from *Streptomyces*; pectin esterase from *A. oryzae* |
| 2 | Microbial strains | The organism itself is the ingredient: probiotics, starter or protective cultures, yeasts, live or inactivated | *B. infantis* M-63; *L. plantarum* Lp-115; *Pichia kluyveri*; inactivated *B. coagulans* |
| 3 | Precision-fermentation proteins | Animal- or plant-identical proteins expressed by engineered microbes | Recombinant αS1-casein; β-lactoglobulin from *A. oryzae*; recombinant lactoferrin |
| 4 | Human-milk oligosaccharides (HMOs) | 2'-FL, 3-FL, LNT, LNnT, sialyllactoses, mixtures | 2'-Fucosyllactose; 2'-FL + difucosyllactose |
| 5 | Sweeteners | High-intensity sweeteners, rare sugars, polyols, sweet proteins | Steviol glycosides; Reb M; allulose; brazzein |
| 6 | Lipids and oils | Oils, structured lipids, PUFA oils, sterols, lecithins, emulsifier lipids | Algal DHA oil; tall oil phytosterols; sunflower lecithin |
| 7 | Proteins (conventional or novel source) | Proteins *not* made by precision fermentation: plant, algae, insect, milk fractions, collagen | Mung bean isolate; Lemna protein; milk-derived lactoferrin; pork collagen |
| 8 | Carbohydrates and fibers | Non-sweetener carbohydrates: oligosaccharides other than HMOs, fibers, gums, starches, β-glucans | GOS; agave inulin; tamarind seed polysaccharide |
| 9 | Botanical extracts and phytochemicals | Plant extracts and purified plant compounds sold for bioactivity | White mulberry leaf extract; dihydroquercetin; soy isoflavones |
| 10 | Colors and carotenoids | Ingredients used mainly for color, plus carotenoids | Lutein; astaxanthin from *Haematococcus*; spirulina extract |
| 11 | Nutrients | Vitamins, minerals, amino acids, nutrient-like compounds | PQQ; ergothioneine; iron complexes; copper |
| 12 | Processing aids and antimicrobials | **Processing aids:** Only substances used for machinery or mechanical-physical processing, such as lubricants, release agents, antifoams, filtration aids and propellants. **Antimicrobials:** Phages, antimicrobial washes, preservatives. | Bacteriophage cocktails; chlorine dioxide; HFC-134a |
| 13 | Biomass and whole-cell ingredients | Dried microbial, microalgal or fungal biomass, or cultured preparations, eaten as food (whole *plants* go to class 15) | *Euglena* biomass; Chlorella flour; cultured corn starch; mycelium |
| 14 | Other | Anything that fits nowhere else, including non-lipid emulsifiers, chelators and functional polymers that are not machinery or mechanical-physical processing aids | Basic methacrylate copolymer; EDTA; MIP-MPEG |
| 15 | Whole foods and minimally processed ingredients | Whole or milled plant and animal foods with no purification step: flours, seeds, fruit and vegetable powders, whole milk powders, whole aquatic plants (added Nov 2 2026, Bryan) | Sweet lupin flour; canary seed; breadfruit flour; dehulled hemp seed; tomato powder; duckweed |

## Flags

**`route`:** How the substance is made.
- `conventional`: Extraction or physical processing of a traditional source.
- `chemical`: Chemical synthesis.
- `fermentation_native`: Fermentation with a non-engineered organism.
- `fermentation_engineered`: An engineered or "expressing" strain.
- `enzymatic_conversion`: Enzymatic conversion, e.g. Reb M from stevia leaf.
- `unclear`: The record doesn't say.

**`novelty`:** Computed automatically, not hand-coded.
- `first_in_class`: The first notice for that substance.
- `follow_on`: A later notice for the same or a near-identical substance, e.g. the 20th 2'-FL notice.

## Borderline calls (decided by Bryan, Nov 2 2026)
1. **Inactivated probiotics** (e.g. heat-killed *B. coagulans*): Class 2 (strain), or class 13 (biomass)? **DECIDED: 2.**
2. **Ergothioneine made by engineered *E. coli*:** Class 11 (nutrient) with route `fermentation_engineered`? **DECIDED: Yes.**
3. **Steviol glycosides from engineered yeast:** Class 5 (sweetener) with route `fermentation_engineered`, not class 3? **DECIDED: Class 5.** Class 3 is proteins only.
4. **Lactoferrin:** Class 7 when it comes from milk, and class 3 when it is recombinant? **DECIDED: Yes.**
5. **Leghemoglobin (Impossible's heme protein):** Class 3, even though it is used for color and flavor? **DECIDED: 3.**
6. **Emulsifiers that aren't lipids:** **DECIDED: Class 14 (Other).** Processing aids (class 12) are only substances specific to machinery or mechanical-physical processing.
7. **Missing or split classes:** **DECIDED: Added Class 15 (Whole foods and minimally processed ingredients) on Nov 2, 2026 (15 classes total).**

## Process
1. ~~Bryan edits this codebook.~~ Done Nov 2 2026.
2. Claude codes all 1,360 notices against it, using two independent AI passes and flagging disagreements.
3. Bryan hand-checks a random 150 (κ agreement target ≥ 0.8). This is tracker floor 4.
4. Analysis: review time and outcome by class.

## Hand-check rulings (Bryan, Nov 2 2026)
- Quillaia extract and poloxamer fatty acid esters: class 12. They are used mainly as defoamers in food processing, and antifoams count as processing aids.
- Sucrose fatty acid esters / sucrose oligoesters and SAIB: class 6.
- Apple peel powder and chicory flour: class 8. Quinoa sprout powder and wattle seeds: class 9 (not 15).
