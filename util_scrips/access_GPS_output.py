import os
import json

base_path = "/llm_output_GPS"

results = {"GPS avaliable:": int,
           "Road names w/o GPS": int,
           "Road names w GPS": int,
           "Total count": int,
           "Avg confidence": float}

# Loop through all case directories (e.g., 23CN0102, 23CN0103, etc.)
for case_name in os.listdir(base_path):
    case_path = os.path.join(base_path, case_name)
    
    if not os.path.isdir(case_path):
        continue  # Skip if not a directory

    # Get all subdirectories inside each case (should be one with timestamp)
    subdirs = [d for d in os.listdir(case_path) if os.path.isdir(os.path.join(case_path, d))]
    
    if not subdirs:
        print(f"No timestamped subdirectory found in {case_name}")
        continue

    # If there's more than one, pick the latest modified
    subdirs.sort(key=lambda d: os.path.getmtime(os.path.join(case_path, d)), reverse=True)
    latest_subdir = os.path.join(case_path, subdirs[0])

    # Path to response.json
    response_path = os.path.join(latest_subdir, "response.json")
    
    if os.path.exists(response_path):
        with open(response_path, "r") as f:
            response_data = json.load(f)

            results["Total count"] += 1
            results["Avg confidence"] +=  response_data["Confidence"]
            if response_data["Street names"] != "" and response_data["GPS unknown"] == True:
                results["Road names w/o GPS"] += 1
            elif response_data["Street names"] != "" and response_data["GPS unknown"] == False:
                results["Road names w GPS"] += 1
            if response_data["GPS unknown"] == True:
                results["GPS avaliable:"] += 1
               

    else:
        print(f"response.json not found in {latest_subdir}")

output_path = os.path.join(base_path, "gps_summary.json")
with open(output_path, "w") as out_file:
    json.dump(results, out_file, indent=4)

print(f"\n Saved summary JSON to: {output_path}")