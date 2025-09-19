# Exploring the Capabilities of LLMs in Imputing Missing Industry-Grade Accident Data for Scenario Generation

*By **Younis Akel** and **Christopher Axt** (2025)*

This repository contains the code and supporting assets for the  master’s thesis mentioned above.


The project investigates whether large language models can impute missing values in the iGLAD accident database, and whether those imputed values can be used to generate traffic scenarios in **OpenSCENARIO** and **OpenDRIVE**.

---

## Thesis Link

https://hdl.handle.net/2077/89660

---

## Repository Structure

├── README\.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── scripts/
├── src/
│ &nbsp;&nbsp;&nbsp;  ├── data_access/
│ &nbsp;&nbsp;&nbsp;  ├── analysis/
│ &nbsp;&nbsp;&nbsp;  └── util/
├── notebooks/
├── data/
├── xml/
└── artifacts/

---

## Files & Directories

### scripts/
- **run_infer_model.py** — prompt an Ollama model to impute **one variable** for a single case; saves each iteration as JSON under `artifacts/llm_output/<CASE>/<TIMESTAMP>/`.
- **run_infer_model_loop.py** — run **multiple iterations** and save all parsed responses as one JSON under `artifacts/llm_output_loop/<CASE>/`.
- **run_infer_model_street_extractor.py** — batch-extract **street names** from ACCIDENT descriptions; outputs to `artifacts/llm_output_GPS/<CASE>/<TIMESTAMP>/`.
- **run_result_model.py** — overwrite selected values in `data/Processed_csv/*_OG.csv` copies to create **missingness**, run the imputer for each case, and save a per-variable replacement log in `artifacts/`.
- **cp_responses.sh** — helper script to copy or reorganise response files (update paths inside to point to `artifacts/`).

### src/data_access/
- **data_processing.py** — split `data/IGLAD_MERGEDATA_2023-2023_MODIFIED.xlsx` into per-case CSV/Excel files under `data/Processed_*`.
- **access_inference_data.py** — merge per-iteration `response_*.json` into `all_responses.json` and attach **original values** (from Excel or CSV).
- **extract_data.py** — walk `artifacts/llm_output/<BASE>/<CASE>/<TIMESTAMP>/all_responses.json` and print concise **per-variable** summaries.

### src/analysis/
- **country_similarity.py** — build a **wide per-case table**, vectorize text/categorical/numeric features, compute **cosine similarities**, and plot clusters by country.
- **inter_country_similarity_analytics.py** — alternative flattening + **Gower distance** analysis with participant columns replicated per slot.

### src/util/
- **access_GPS_output.py** — summarises GPS extraction results from `artifacts/llm_output_GPS/`: counts cases with/without GPS, aggregates street names, and saves a `gps_summary.json`.
- **combine_sheets.py** — merges all sheets of an Excel file into one combined sheet (helper for demo/example datasets).
- **convert_codes.py** — replaces coded categorical values in the iGLAD Excel sheets with human-readable descriptions using `iglad_codes.xlsx`; outputs a cleaned workbook (`IGLAD_MERGEDATA_2023-2023_MODIFIED.xlsx`).
- **descriptions\.py** — dictionary mapping iGLAD variable codes (e.g., `CASENR`, `COLSPEED1`\) to descriptive labels; used in `convert_codes.py`.
- **export_map.py** — queries the OpenStreetMap Overpass API for intersections or coordinates, saves the surrounding road network to `.osm` files (used for scenario generation).
- **road_extractor.py** — filters an OpenDRIVE `.xodr` file to keep only selected streets (or remove by ID), cleaning unused junctions and saving a reduced road network.

### data/
- **Case_IDs.xlsx** — list of case identifiers used in the experiments (to select which cases to run imputation on).
- **final_context_mapping.csv** — mapping of road type/context categories to model-aligned phrases (used in Cycle 4b; this file underpins the best road-type results).
- **iglad_codes.xlsx** — official iGLAD codebook of categorical variable codes and their descriptions, used by `convert_codes.py`.

### xml/
- **manual_scenario(location).xosc** — manually recreated OpenSCENARIO file of a selected iGLAD case (used for RQ1, “manual case recreation”).
- **road_network.xosc** — scenario-level road network definition generated from the accident’s GPS/location (OpenSCENARIO RoadNetwork element).
- **RoutesAtExample3.xosc** — participant routes derived from the selected case (OpenSCENARIO RouteCatalog/Storyboard).
- **vehicle_spawn.xosc** — entity definitions including participant vehicles, spawn points, and initial speeds.
- **example_3_map.xodr** — OpenDRIVE map generated via Overpass/OSM for the accident area.
- **output.xodr** — processed OpenDRIVE map (e.g., cleaned or subset using `road_extractor.py`).
- **basic_scenario.xosc** — stripped-down OpenSCENARIO variant containing only the minimum **basic variables** (as defined in Table 5.3 of the thesis).

---

## Authors

- **Younis Akel** — Department of Computer Science and Engineering, Chalmers University of Technology & University of Gothenburg (Gothenburg, Sweden).  
- **Christopher Axt** — Department of Computer Science and Engineering, Chalmers University of Technology & University of Gothenburg (Gothenburg, Sweden).

*This thesis was conducted in collaboration with RISE - Research Institutes of Sweden, under the supervision of **Fredrik Warg** and **Thanh Bui**, as part of their Synergies project.*

*This work was partly funded by the European Union within the Synergies project. Views and opinions expressed are however those of the author(s) only and do not necessarily reflect those of the European Union or European Climate, Infrastructure and Environment Executive Agency (CINEA). Neither the European Union nor the granting authority can be held responsible for them.* 
