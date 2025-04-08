import random
import pandas as pd
import os
import argparse
import json



# Import the data
# Pick a variable of interest
# load in the excel file
# loop through the sheets to find where col name == variable of interest
# remove all rows where col name has unknown value, not applicable.
# adjust prompt to give it list of options for categorical variables
# Remove all rows where that variable is unknown

# Get case numbers from dataset where wanted missing value EXISTS
# Then we save to somewhere and remove the value to impute from the randomly selected 10
country_dict_norm = {"US": 6,
                "DE": 4,
                "CN": 4,
                "IN":2,
                "CZ": 2,
                "KR": 1,
                "IT": 1,
                "FR": 1,
                "AT": 1}

country_dict_RT = {"US": 0,
                "DE": 6,
                "CN": 6,
                "IN":3,
                "CZ": 3,
                "KR": 1,
                "IT": 1,
                "FR": 1,
                "AT": 1}

country_dict_GPS = {"US": 0,
                "DE": 6,
                "CN": 6,
                "IN":4,
                "CZ": 4,
                "KR": 2,
                "IT": 0,
                "FR": 0,
                "AT": 0}

log_path="replacement_log.json"
# Start process 10 times in sequence to run model with casenr as flag.

def filter_complete_casenumbers(col_name: str):
    """
    Extract all case numbers from the dataset where the variable of interest exists
    """
    xls = pd.ExcelFile("/dataSSD/iGLAD/2023/IGLAD_MERGEDATA_2023-2023_MODIFIED.xlsx")

    country_case_sample_dict = {}

    for sheet_name in xls.sheet_names:
        df = xls.parse(sheet_name)
        if col_name in df.columns:

            print(df.columns)

            df[col_name] = df[col_name].astype(str).str.lower()

            # First filter cases so our value to impute is there
            df = df[df[col_name] != "unknown"]
            df = df[df[df[col_name] != "other"]]
            df = df[df[col_name] != "not applicable"]

            country_dict = {}
            if col_name == "Road type":
                country_dict = country_dict_RT
            elif col_name == "GPS latitude" or col_name == "GPS longitude":
                country_dict = country_dict_GPS
            else:
                country_dict = country_dict_norm

            for country, sample_size in country_dict.items():
                # Get all cases mathcing with the specific country
                cases = []
                for index, case_number in df["Case number"].items():
                    if case_number[2:4] == country:
                        cases.append(case_number)
                selected_cases = random.sample(cases, sample_size)
                country_case_sample_dict[country] = selected_cases

    return country_case_sample_dict

def replace_variable_of_interest(col_name: str, caseNrs: list[str]):
    """
    Replace the variable value with pd.NA:
    - In ACCIDENT table: replace entire column (or specific logic if needed).
    - In PARTICIPANT table: replace for first participant with non-'unknown' value.
    
    Logs which variable/participant was changed (only for PARTICIPANT table).
    """
    replacement_log = {}

    for caseID in caseNrs:
        case_log = {"variable": col_name}

        # === ACCIDENT table ===
        accident_path = f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT_OG.csv"
        accident_df = None

        if os.path.exists(accident_path):
            accident_df = pd.read_csv(accident_path)

            if col_name in accident_df.columns:
                accident_df[col_name] = pd.NA
                print(f"Replaced '{col_name}' in ACCIDENT table for case {caseID}")

                # GPS special case
                if col_name == "GPS latitude" and "GPS longitude" in accident_df.columns:
                    accident_df["GPS longitude"] = pd.NA
                    print(f"Also nulled 'GPS longitude' for case {caseID}")

                # Save updated accident file
            output_path = f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT.csv"
            accident_df.to_csv(output_path, index=False)
            print(f"Updated ACCIDENT CSV saved: {output_path}")

        # === PARTICIPANT table ===
        participant_path = f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT_OG.csv"
        if not os.path.exists(participant_path):
            continue

        participant_df = pd.read_csv(participant_path)

        if col_name in participant_df.columns:
        
            for idx, row in participant_df.iterrows():
                value = str(row[col_name]).strip().lower()
                if value != "unknown" and value != "other" and value != "not applicable" and value != "not applicable (only for participants w/o collision)":
                    participant_df.at[idx, col_name] = pd.NA
                    participant_number = row.get("Participant number", None)
                    case_log["participant"] = participant_number
                    replacement_log[caseID] = case_log
                    print(f"Replaced '{col_name}' in case {caseID}, participant {participant_number}")
                    break  # Only one replacement per case

        # Save updated participant file
        output_path = f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT.csv"
        participant_df.to_csv(output_path, index=False)
        print(f"Updated PARTICIPANT CSV saved: {output_path}")

    return replacement_log


def main():

    arguments = handle_arguments()

    var_to_impute = arguments.variable

    # country_case_sample_dict = filter_complete_casenumbers(var_to_impute)

    # We know cases we want to impute, so we skip the filtering step
    country_case_sample_array = []
    if var_to_impute == "Road type":
        country_case_sample_array = [
            "23KR0059", "23IT0015", "23CN0103", "23DE0189", "23DE0169",
            "23CZ0072", "23DE0053", "23CN0167", "23CN0017", "23IN0036",
            "23FR0014", "23IN0008", "23DE0193", "23IN0085", "23AT0023",
            "23CN0135", "23CZ0093", "23DE0106", "23DE0181", "23CZ0002",
            "23CN0002", "23CN0052"
        ]
    elif var_to_impute == "Primary collision - collision speed":
        country_case_sample_array = [
            "23IT0031", "23US0139", "23DE0059", "23US0298", "23IN0063",
            "23US0136", "23DE0077", "23CN0181", "23DE0194", "23US0023",
            "23CZ0072", "23CN0019", "23DE0107", "23FR0014", "23CN0004",
            "23IN0100", "23US0112", "23CN0151", "23AT0012", "23CZ0095",
            "23US0244", "23KR0063"
        ]
    elif "GPS" in var_to_impute:
        country_case_sample_array = [
        "23CZ0023", "23CZ0088", "23IN0072", "23CN0065", "23CN0060",
        "23DE0004", "23CN0030", "23DE0138", "23IN0003", "23DE0174",
        "23CZ0005", "23DE0192", "23CN0064", "23KR0048", "23IN0028",
        "23KR0042", "23DE0021", "23IN0080", "23CN0097", "23DE0038",
        "23CN0076", "23CZ0025"
        ]
    
    new_log = {}
    for cases in country_case_sample_array:
        new_log.update(replace_variable_of_interest(var_to_impute, cases))
        
        for casenr in cases:
            os.system(f"python run_infer_model.py -l 20 -c {casenr} -m llama3.3:latest -v '{var_to_impute}'" )

    with open(var_to_impute + "_" + log_path, "w") as f:
        json.dump(new_log, f, indent=2)
        print(f"\nReplacement log saved to: {var_to_impute + "_" + log_path}")
        print(f"Selected cases: {country_case_sample_array}")

def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-v", "--variable", type=str, help="The variable to impute", required=True)

    return parser.parse_args()

main()
