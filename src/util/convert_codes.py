import os
import pandas as pd
from descriptions import description_dict

sheets = ["ACCIDENT", "PARTICIPANT", "OCCUPANT", "SAFETYSYSTEM"]

dataframe = pd.read_excel("/dataSSD/iGLAD/2023/IGLAD_MERGEDDATA_2023-2023_wanted_sheets.xlsx", sheet_name=sheets, header=0, dtype=str)
codes = pd.read_excel("/dataSSD/iGLAD/2023/Codes.xlsx", dtype=str)
code_dict = {}

for code in codes.columns:
    split_code = code.split(" ")
    if split_code.__len__() > 1:
        if split_code[1].lower() == "code":
            filtered_codes = codes.dropna(subset=[f"{split_code[0]} Code", f"{split_code[0]} Description"])
            code_dict[split_code[0]] = filtered_codes.set_index(f"{split_code[0]} Code")[f"{split_code[0]} Description"].to_dict()


for sheet in dataframe.values():
    if "COUNTRY" in sheet.columns and "ACCTYPE" in sheet.columns:
        matching_countries = sheet["COUNTRY"].isin(codes["LHTCC"])

        if "ACCTYPELEFT" in code_dict:
            sheet.loc[matching_countries, "ACCTYPE"] = sheet.loc[matching_countries, "ACCTYPE"].map(code_dict["ACCTYPELEFT"])


    for key in sheet.columns:
        if key in code_dict:
            if key == "ACCTYPE":
                # exclude rows already processed
                already_processed_rows = sheet["COUNTRY"].isin(codes["LHTCC"])
                unmapped_rows = ~already_processed_rows
                # Map only the remaining rows
                sheet.loc[unmapped_rows, key] = sheet.loc[unmapped_rows, key].map(code_dict[key]).fillna(
                    sheet.loc[unmapped_rows, key]
                )
            else:
                # Apply mapping for other columns
                sheet[key] = sheet[key].map(code_dict[key]).fillna(sheet[key])

    sheet.rename(columns=description_dict, inplace=True)
# save
with pd.ExcelWriter("/dataSSD/iGLAD/2023/IGLAD_MERGEDATA_2023-2023_MODIFIED.xlsx", engine="openpyxl") as writer:
    for sheet_name, df in dataframe.items():
        df.to_excel(writer, sheet_name=sheet_name, index=False)
