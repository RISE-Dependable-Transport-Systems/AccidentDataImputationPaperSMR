import os
import json
import pandas as pd
from glob import glob
import numpy as np

def convert_numpy_types(obj):
    if isinstance(obj, (np.integer, np.int64)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64)):
        return float(obj)
    elif pd.isna(obj):
        return None
    return obj

varable = ""
# Constants
EXCEL_PATH = "/dataSSD/iGLAD/2023/IGLAD_MERGEDDATA_2023-2023_wanted_sheets.xlsx"
REPLACEMENT_LOG_PATH = "replacement_log.json"

# Base dir to variable mapping
BASE_DIR_TO_VARIABLE = {
    "MODEL": "Vehicle model",
    "MAKE": "Vehicle make",
    "GPS_LONG_LAT": ["GPS latitude", "GPS longitude"],
    "ROADTYPE": "Road type",
    "SPEED": "Primary collision - driving speed",
    "COLSPEED1": "Primary collision - collision speed ",
    "MEAN_DECEL": "Primary collision - mean deceleration",
    "DECEL_DIST": "Primary collision - deceleration distance"
}

variable_dict = {"Road type":"ROADTYPE",
                 "Primary collision - collision speed ": "COLSPEED1",
                 "Primary collision - mean deceleration": "DECEL1",
                 "Primary collision - deceleration distance": "DECDIST1",
                 "Primary collision - driving speed":"INISPEED1",
                 "Vehicle make": "VEHMAKE",
                 "Vehicle model": "MODEL",
                 "GPS longitude": "GPSLONG",
                 "GPS latitude": "GPSLAT"}

# Load Excel sheets
accident_df = pd.read_excel(EXCEL_PATH, sheet_name="ACCIDENT", header=0)
participant_df = pd.read_excel(EXCEL_PATH, sheet_name="PARTICIPANT", header=0)

# Load replacement log
with open(REPLACEMENT_LOG_PATH, "r") as f:
    replacement_log = json.load(f)

# Root directory where your case folders live
BASE_ROOT = "../"

# Go through each base directory
#for base_dir in BASE_DIR_TO_VARIABLE:
base_dir = "ROADTYPE"
base_path = os.path.join(BASE_ROOT, base_dir)
#if not os.path.isdir(base_path):
 #   continue
if base_dir == "GPS_LONG_LAT":
    variable = [variable_dict["GPS latitude"], variable_dict["GPS longitude"]]
else:
    variable = BASE_DIR_TO_VARIABLE[base_dir]

for case_id in os.listdir(base_path):
    case_path = os.path.join(base_path, case_id)
    if not os.path.isdir(case_path):
        continue

    # Get participant and variable from replacement log
    if base_dir != "ROADTYPE" and base_dir != "GPS_LONG_LAT":
        if case_id not in replacement_log:
            print(f"Skipping {case_id}: not found in replacement_log.json")
            continue

        log_entry = replacement_log[case_id]
        participant_number = log_entry.get("participant")
        case_variable = log_entry.get("variable")

        if participant_number is None or case_variable is None:
            print(f"Skipping {case_id}: incomplete info in replacement_log.json")
            continue

    for subfolder in os.listdir(case_path):
        subfolder_path = os.path.join(case_path, subfolder)
        if not os.path.isdir(subfolder_path):
            continue

        response_files = sorted(glob(os.path.join(subfolder_path, "response_*.json")))
        merged_responses = []

        for response_file in response_files:
            with open(response_file, "r") as f:
                response_data = json.load(f)

            # Determine original_value
            if isinstance(variable, list):  # GPS_LONG_LAT
                row = accident_df[accident_df["CASENR"] == case_id] 
                original_value = {
                    v: row[v].values[0] if v in row.columns and not row[v].isna().values[0] else None
                    for v in variable
                }
            elif variable_dict[variable] in accident_df.columns:
                row = accident_df[accident_df["CASENR"] == case_id] 
                original_value = row[variable_dict[variable]].values[0] if not row.empty else None 
            elif variable_dict[variable] in participant_df.columns:
                row = participant_df[
                    (participant_df["CASENR"] == case_id) & 
                    (participant_df["PARTNR"] == participant_number) 
                ]
                original_value = row[variable_dict[variable]].values[0] if not row.empty else None 
            else:
                original_value = None

            response_data["original_value"] = original_value
            response_data["variable"] = variable
            merged_responses.append(response_data)

        # Save merged file
        output_path = os.path.join(subfolder_path, "all_responses.json")
        with open(output_path, "w") as f:
            json.dump(merged_responses, f, indent=2, default=convert_numpy_types)

        print(f"Merged {len(response_files)} responses to: {output_path}")
