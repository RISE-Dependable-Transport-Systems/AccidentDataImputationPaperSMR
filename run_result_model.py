import random
import pandas as pd
import os
import argparse


# Import the data
# Pick a variable of interest
# load in the excel file
# loop through the sheets to find where col name == variable of interest
# remove all rows where col name has unknown value, not applicable.
# adjust prompt to give it list of options for categorical variables
# Remove all rows where that variable is unknown

# Get case numbers from dataset where wanted missing value EXISTS
# Then we save to somewhere and remove the value to impute from the randomly selected 10
country_dict_norm = {"United States": 6,
                "Germany": 4,
                "China": 4,
                "India":2,
                "Czech Republic": 2,
                "South Korea": 1,
                "Italy": 1,
                "France": 1,
                "Austria": 1}

country_dict_RT = {"United States": 0,
                "Germany": 6,
                "China": 6,
                "India":3,
                "Czech Republic": 3,
                "South Korea": 1,
                "Italy": 1,
                "France": 1,
                "Austria": 1}

country_dict_GPS = {"United States": 0,
                "Germany": 6,
                "China": 6,
                "India":4,
                "Czech Republic": 4,
                "South Korea": 2,
                "Italy": 0,
                "France": 0,
                "Austria": 0}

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

            df[col_name] = df[col_name].astype(str).str.lower()

            # First filter cases so our value to impute is there
            df = df[df[col_name] != "unknown"]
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
                temp_df = df[df["COUNTRY"] == country]
                selected_cases = random.sample(temp_df["Case number"].tolist(), sample_size)
                country_case_sample_dict[country] = selected_cases
                 

    return country_case_sample_dict 

def replace_variable_of_interest(col_name: str, caseNrs: list[str]):
    """
    Replace the values for the variable of interest to represent
    an empty field.  
    """
    for caseID in caseNrs:
        csv_dfs = {
        "ACCIDENT": pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT_OG.csv"),
        "PARTICIPANT": pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT_OG.csv"),
        "SAFETYSYSTEM": pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_SAFETYSYSTEM_OG.csv"),
        "OCCUPANT": pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_OCCUPANT_OG.csv"),
        }

        for filename, csv in csv_dfs.items():
            if col_name in csv.columns:
                csv[col_name] = pd.NA
                if col_name == "GPS latitude":
                    csv["GPS longitude"] == pd.NA

            output_csv_file = f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_{filename}.csv"
            csv.to_csv(output_csv_file, index=False)
            print(f"CSV file saved: {output_csv_file}")
        


def main():

    arguments = handle_arguments()

    var_to_impute = arguments.variable

    country_case_sample_dict = filter_complete_casenumbers(var_to_impute)

    for cases in country_case_sample_dict.values():
        replace_variable_of_interest(var_to_impute, cases)

        for casenr in cases:
            os.system(f"python run_infer_model.py -l 20 -c {casenr} -m llama3.3:latest -v '{var_to_impute}'" )
    
    print(f"Selected cases: {country_case_sample_dict}")

def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-v", "--variable", type=str, help="The variable to impute", required=True)

    return parser.parse_args()

main()
