import pandas as pd
# All accident columns then participant 1 columns then participant 2...


# Preprocessing:
    # Move particpants into column level
    # Specify which pandas rows are categorical, numerical, or textual

sheets = ["ACCIDENT", "PARTICIPANT"]

countries = ['AT', 'CN', 'CZ', 'DE', 'FR', 'IN', 'IT', 'KR', 'US']

part_vars = [
    "CASENR", "PARTNR", "PARTTYPE", "VEHMAKE", "MODEL", "REGYEAR", "VEHMASS",
    "GVWEIGHT", "ENGINE", "POWER", "SEATS", "TRAILER", "VLIM", "OPPON1",
    "NROPPON1", "CDC1DIRE", "CDC1AREA", "CDC1LONG", "CDC1VERT", "CDC1TYPE",
    "CDC1EXTT", "CDC1PERC", "INISPEED1", "DECEL1", "DECDIST1", "DEFANG1",
    "COLSPEED1", "DELTAV1", "EES1", "OPPON2", "NROPPON2", "CDC2DIRE",
    "CDC2AREA", "CDC2LONG", "CDC2VERT", "CDC2TYPE", "CDC2EXTT", "CDC2PERC",
    "INISPEED2", "DECEL2", "DECDIST2", "DEFANG2", "COLSPEED2", "DELTAV2",
    "EES2", "FACTOR1", "FACTOR2", "FACTOR3", "SCENARIOTYPE", "CHECK_RECO1",
    "CHECK_RECO2", "CHECK_RECO3"
]

dfs = pd.read_excel("/dataSSD/iGLAD/2023/IGLAD_MergedData_2023-2023.xlsx", header=0, sheet_name=sheets)

# Accident table: One row per caseID
# Participant table: Max 5 rows per caseID

accident_df = dfs["ACCIDENT"].copy()

# 2 Dfs:
    # 1 is the participant table
    # 2 is the new participant table where caseIDs are put on one row

# step1: Create new participant table with the column names up to 5x
new_participant_df = pd.DataFrame(columns=dfs["PARTICIPANT"].columns)
# Loop to duplicate columns 5 times
for i in range(4):
    for col in new_participant_df.columns:
        new_participant_df[f'{col}_participant_{i+1}'] = new_participant_df[col]

# step2: sort participant table based on caseID
dfs["PARTICIPANT"].sort_values(by="CASENR", inplace=True)

# step3: loop through partiicpant table, if caseID is the same, append to same row of new participant table.
first_row = dfs["PARTICIPANT"].iloc[0]
#new_participant_df = pd.concat([new_participant_df, pd.DataFrame(first_row)], ignore_index=True)
new_participant_data = {}
#print(new_participant_df)
previous_casenr = first_row["CASENR"]
i = 0
for index, row in dfs["PARTICIPANT"].iterrows():
    # if the caseID is the same as previous row, append to same row
    #print(row)

    case_id = row["CASENR"]

    if case_id not in new_participant_data:
        i = 0
        new_participant_data[case_id] = {"CASENR": case_id}

    for var in part_vars:
        if var != "CASENR":
            new_participant_data[case_id][f"{var}_participant_{i+1}"] = row[var]
    i+=1

    '''
    if index == 5:
        break
    '''

    '''
    if row["CASENR"] == previous_casenr:
        for var_name in part_vars:
            new_participant_df[f'{var_name}_participant_{i+1}'] = row[var_name]
        i+=1
    else:
        i = 0
        previous_casenr = row["CASENR"]
        new_participant_df = pd.concat([new_participant_df, row], ignore_index=True)
    '''

#step4: Add country to the new dataframe
casenr_country_mapping = accident_df[['CASENR', 'COUNTRY']]
merged_df = pd.concat([new_participant_df.set_index('CASENR'), casenr_country_mapping.set_index('CASENR')])

print(casenr_country_mapping)
country_categorized_dataframe = {}
for country in countries:
    country_categorized_dataframe[country] = merged_df[merged_df["COUNTRY"] == country]
#print(country_categorized_dataframe["US"])
print(country_categorized_dataframe)
#new_participant_df["Country"] =


#new_participant_df = pd.DataFrame(new_participant_data.values())
# organize participant table:
    # Go through

#print(new_participant_df)
