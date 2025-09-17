import os
import json
import pandas as pd

from collections import defaultdict

base_dir = ["MODEL", "MAKE", "GPS_LONG_LAT", "ROADTYPE", "SPEED", "COLSPEED1", "MEAN_DECEL", "DECEL_DIST"]
case_all_response = {}

# Step 1: Load all all_responses.json files
for base in base_dir:
    path = f"../llm_output/{base}/"
    if not os.path.exists(path):
        print(f"Skipping missing directory: {path}")
        continue

    for case in os.listdir(path):
        case_path = os.path.join(path, case)
        if not os.path.isdir(case_path):
            continue

        time_dirs = os.listdir(case_path)
        if not time_dirs:
            continue

        response_path = os.path.join(case_path, time_dirs[0], "all_responses.json")
        if not os.path.exists(response_path):
            continue

        with open(response_path, "r") as f:
            try:
                json_file = json.load(f)
                case_all_response[case] = json_file
            except json.JSONDecodeError:
                print(f"Warning: Failed to decode JSON in {response_path}")

# Step 2: Analyze results
result_dict_list = defaultdict(dict)  # { variable_name: { caseID: result_dict } }

for case, responses in case_all_response.items():
    if not responses:
        continue

    correct_count = 0
    determined_values = []
    confidence_values = []
    variable_name = responses[0]["variable"]

    for obj in responses:
        determined_values.append(obj["determined_value"])
        confidence_values.append(obj["confidence"])
        if int(obj["determined_value"]) == int(obj["original_value"]):
            correct_count += 1

    result_dict = {
        "percentage_correct": (correct_count * 100) / len(responses),
        "lowest_val": min(determined_values),
        "highest_val": max(determined_values),
        "avg_confidence": sum(confidence_values) / len(confidence_values)
    }

    result_dict_list[variable_name][case] = result_dict

# Step 3: Output tables
for var, case_results in result_dict_list.items():
    df = pd.DataFrame.from_dict(case_results, orient="index")
    print(f"\n=== Results for variable: {var} ===")
    print(df.head())
