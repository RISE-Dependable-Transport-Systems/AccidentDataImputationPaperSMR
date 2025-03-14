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

# Randomly select 10 values from list
def select_casenrs(casenrs):
    return random.sample(casenrs, 10)

# Start process 10 times in sequence to run model with casenr as flag.

def filter_complete_casenumbers(col_name: str):
    """
    Extract all case numbers from the dataset where the variable of interest exists
    """
    xls = pd.ExcelFile("/dataSSD/iGLAD/2023/IGLAD_MERGEDATA_2023-2023_MODIFIED.xlsx")

    casenrs = []

    for sheet_name in xls.sheet_names:
        df = xls.parse(sheet_name)
        if col_name in df.columns:

            df[col_name] = df[col_name].astype(str).str.lower()

            df = df[df[col_name] != "unknown"]
            df = df[df[col_name] != "not applicable"]
            casenrs.extend(df["Case number"].tolist())

    return casenrs

def replace_variable_of_interest(col_name: str, caseNrs: list[str]):
    """
    Replace the values for the variable of interest to represent
    an empty field.  
    """
    for caseID in caseNrs:
        csv_dfs = {}
        csv_dfs.update("ACCIDENT", pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT_OG.csv"))
        csv_dfs.update("PARTICIPANT", pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT_OG.csv"))
        csv_dfs.update("SAFETYSYSTEM", pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_SAFETYSYSTEM_OG.csv"))
        csv_dfs.update("OCCUPANT", pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_OCCUPANT_OG.csv"))

        for filename, csv in csv_dfs.items():
            if col_name in csv.columns:
                csv[col_name] = pd.NA

            for filtered_df in csv.items():
                output_csv_file = f"./Processed_csv/{caseID}_{filename}.csv"
                filtered_df.to_csv(output_csv_file, index=False)
                print(f"CSV file saved: {output_csv_file}")
        


def main():

    arguments = handle_arguments()

    var_to_impute = arguments.variable

    casenrs = filter_complete_casenumbers(var_to_impute)

    random_case_nrs = select_casenrs(casenrs)

    print(random_case_nrs)

    for casenr in random_case_nrs:
        os.system(f"python run_infer_model.py -l 2 -c {casenr} -m llama3.3:latest -v '{var_to_impute}'" )


def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-v", "--variable", type=str, help="The variable to impute", required=True)

    return parser.parse_args()

main()