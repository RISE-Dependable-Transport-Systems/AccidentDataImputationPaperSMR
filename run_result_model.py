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

def cleanup_dataset(col_name: str):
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



def main():

    arguments = handle_arguments()

    var_to_impute = arguments.variable

    casenrs = cleanup_dataset(var_to_impute)

    random_case_nrs = select_casenrs(casenrs)

    print(random_case_nrs)

    for casenr in random_case_nrs:
        os.system(f"python run_infer_model.py -l 2 -c {casenr} -m llama3.3:latest -v '{var_to_impute}'" )


def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-v", "--variable", type=str, help="The variable to impute", required=True)

    return parser.parse_args()

main()