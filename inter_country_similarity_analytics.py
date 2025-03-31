import pandas as pd
from pandas.api.types import is_string_dtype
from deepchecks.utils.gower_distance import gower_matrix
import numpy as np
import gower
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

# step2: sort participant table based on caseID
dfs["PARTICIPANT"].sort_values(by="CASENR", inplace=True)

# step3: loop through partiicpant table, if caseID is the same, append to same row of new participant table.
first_row = dfs["PARTICIPANT"].iloc[0]
new_participant_data = {}
previous_casenr = first_row["CASENR"]
i = 0
for index, row in dfs["PARTICIPANT"].iterrows():

    case_id = row["CASENR"]

    if case_id not in new_participant_data:
        i = 0
        new_participant_data[case_id] = {"CASENR": case_id}

    for var in part_vars:
        if var != "CASENR":
            new_participant_data[case_id][f'{var}_participant_{i+1}'] = row[var]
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
#casenr_country_mapping = accident_df[['CASENR', 'COUNTRY']]
new_participant_df = pd.DataFrame.from_records(list(new_participant_data.values()))
merged_df = pd.merge(new_participant_df, accident_df, on="CASENR", how="outer")

country_categorized_df = {}
for country in countries:
    country_categorized_df[country] = merged_df[merged_df["COUNTRY"] == country]
    # print(f"{country}: {country_categorized_df[country]['INISPEED1_participant_1']}") # Example of printing - keep in mind to use {var}_participant_{col_num}

# Cols to remove:
# casenr: we expect this to be different but its separate from the accident
# accident description: neede to convert this via bag of words, however, due to concerns of adding noise we remove. We have acctype etc that describes accident as well based on categories.
# 66666 (not collected) and 99999 (unknown), 77777 = NaN for both categorical and continuous

for key in country_categorized_df:
    print(key)
    country_categorized_df[key] = country_categorized_df[key].drop(columns=["CASENR", "ACCDESC"])


for key, df in country_categorized_df.items():
    df['COUNTRY'] = df['COUNTRY'].astype(str)
    df['COLLTYPE'] = df['COLLTYPE'].astype(str)
    df['ACCTYPE'] = df['ACCTYPE'].astype(str)
    df['ACCTYPEA'] = df['ACCTYPEA'].astype(str) #not sure if should include/if category is correct type
    df['ACCTYPEB'] = df['ACCTYPEB'].astype(str) #not sure if should include/if category is correct type
    df['MAINFACT'] = df['MAINFACT'].astype(str)
    df['ROADTYPE'] = df['ROADTYPE'].astype(str)
    df['ROADSURF'] = df['ROADSURF'].astype(str)
    df['ROADCOND'] = df['ROADCOND'].astype(str)
    df['LANESEPAR'] = df['LANESEPAR'].astype(str)
    df['LIGHTCON'] = df['LIGHTCON'].astype(str)
    df['WEATHER1'] = df['WEATHER1'].astype(str)
    df['WEATHER2'] = df['WEATHER2'].astype(str)
    df['LOCATION'] = df['LOCATION'].astype(str)
    df['ACCSEV'] = df['ACCSEV'].astype(str)
    df['PCMAVAIL'] = df['PCMAVAIL'].astype(str)
    for i in range(0, 5):
        df[f'PARTNR_participant_{i+1}'] = df[f'PARTNR_participant_{i+1}'].astype(str)
        df[f'PARTTYPE_participant_{i+1}'] = df[f'PARTTYPE_participant_{i+1}'].astype(str)
        df[f'VEHMAKE_participant_{i+1}'] = df[f'VEHMAKE_participant_{i+1}'].astype(str)
        df[f'MODEL_participant_{i+1}'] = df[f'MODEL_participant_{i+1}'].astype(str)
        df[f'ENGINE_participant_{i+1}'] = df[f'ENGINE_participant_{i+1}'].astype(str)
        df[f'TRAILER_participant_{i+1}'] = df[f'TRAILER_participant_{i+1}'].astype(str)
        df[f'OPPON1_participant_{i+1}'] = df[f'OPPON1_participant_{i+1}'].astype(str)
        df[f'NROPPON1_participant_{i+1}'] = df[f'NROPPON1_participant_{i+1}'].astype(str)
        df[f'CDC1DIRE_participant_{i+1}'] = df[f'CDC1DIRE_participant_{i+1}'].astype(str)
        df[f'CDC1AREA_participant_{i+1}'] = df[f'CDC1AREA_participant_{i+1}'].astype(str)
        df[f'CDC1LONG_participant_{i+1}'] = df[f'CDC1LONG_participant_{i+1}'].astype(str)
        df[f'CDC1VERT_participant_{i+1}'] = df[f'CDC1VERT_participant_{i+1}'].astype(str)
        df[f'CDC1TYPE_participant_{i+1}'] = df[f'CDC1TYPE_participant_{i+1}'].astype(str)
        df[f'CDC1EXTT_participant_{i+1}'] = df[f'CDC1EXTT_participant_{i+1}'].astype(str)
        df[f'OPPON2_participant_{i+1}'] = df[f'OPPON2_participant_{i+1}'].astype(str)
        df[f'NROPPON2_participant_{i+1}'] = df[f'NROPPON2_participant_{i+1}'].astype(str)
        df[f'CDC2DIRE_participant_{i+1}'] = df[f'CDC2DIRE_participant_{i+1}'].astype(str)
        df[f'CDC2AREA_participant_{i+1}'] = df[f'CDC2AREA_participant_{i+1}'].astype(str)
        df[f'CDC2LONG_participant_{i+1}'] = df[f'CDC2LONG_participant_{i+1}'].astype(str)
        df[f'CDC2VERT_participant_{i+1}'] = df[f'CDC2VERT_participant_{i+1}'].astype(str)
        df[f'CDC2TYPE_participant_{i+1}'] = df[f'CDC2TYPE_participant_{i+1}'].astype(str)
        df[f'CDC2EXTT_participant_{i+1}'] = df[f'CDC2EXTT_participant_{i+1}'].astype(str)
        df[f'FACTOR1_participant_{i+1}'] = df[f'FACTOR1_participant_{i+1}'].astype(str)
        df[f'FACTOR2_participant_{i+1}'] = df[f'FACTOR2_participant_{i+1}'].astype(str)
        df[f'FACTOR3_participant_{i+1}'] = df[f'FACTOR3_participant_{i+1}'].astype(str)
        df[f'SCENARIOTYPE_participant_{i+1}'] = df[f'SCENARIOTYPE_participant_{i+1}'].astype(str)
        df[f'CHECK_RECO1_participant_{i+1}'] = df[f'CHECK_RECO1_participant_{i+1}'].astype(str)
        df[f'CHECK_RECO2_participant_{i+1}'] = df[f'CHECK_RECO2_participant_{i+1}'].astype(str)
        df[f'CHECK_RECO3_participant_{i+1}'] = df[f'CHECK_RECO3_participant_{i+1}'].astype(str)


        df[f'POWER_participant_{i+1}'] = df[f'POWER_participant_{i+1}'].astype(float)
        df[f'SEATS_participant_{i+1}'] = df[f'SEATS_participant_{i+1}'].astype(float)
        df[f'VLIM_participant_{i+1}'] = df[f'VLIM_participant_{i+1}'].astype(float)
        df[f'INISPEED1_participant_{i+1}'] = df[f'INISPEED1_participant_{i+1}'].astype(float)
        df[f'DECEL1_participant_{i+1}'] = df[f'DECEL1_participant_{i+1}'].astype(float)
        df[f'DECDIST1_participant_{i+1}'] = df[f'DECDIST1_participant_{i+1}'].astype(float)
        df[f'DEFANG1_participant_{i+1}'] = df[f'DEFANG1_participant_{i+1}'].astype(float)
        df[f'COLSPEED1_participant_{i+1}'] = df[f'COLSPEED1_participant_{i+1}'].astype(float)
        df[f'DELTAV1_participant_{i+1}'] = df[f'DELTAV1_participant_{i+1}'].astype(float)
        df[f'EES1_participant_{i+1}'] = df[f'EES1_participant_{i+1}'].astype(float)
        df[f'INISPEED2_participant_{i+1}'] = df[f'INISPEED2_participant_{i+1}'].astype(float)
        df[f'DECEL2_participant_{i+1}'] = df[f'DECEL2_participant_{i+1}'].astype(float)
        df[f'DECDIST2_participant_{i+1}'] = df[f'DECDIST2_participant_{i+1}'].astype(float)
        df[f'DEFANG2_participant_{i+1}'] = df[f'DEFANG2_participant_{i+1}'].astype(float)
        df[f'COLSPEED2_participant_{i+1}'] = df[f'COLSPEED2_participant_{i+1}'].astype(float)
        df[f'DELTAV2_participant_{i+1}'] = df[f'DELTAV2_participant_{i+1}'].astype(float)
        df[f'EES2_participant_{i+1}'] = df[f'EES2_participant_{i+1}'].astype(float)
        df[f'GVWEIGHT_participant_{i+1}'] = df[f'GVWEIGHT_participant_{i+1}'].astype(float)
        df['GPSLAT'] = df['GPSLAT'].astype(float)
        df['GPSLONG'] = df['GPSLONG'].astype(float)



for key in country_categorized_df:
    numeric_cols = country_categorized_df[key].select_dtypes(include=['number']).columns
    for numeric_col in numeric_cols:
        country_categorized_df[key][numeric_col] =  country_categorized_df[key][numeric_col].replace({99999: merged_df[numeric_col].mean(skipna=True) , '99999': merged_df[numeric_col].mean(skipna=True), 66666: merged_df[numeric_col].mean(skipna=True), '66666': merged_df[numeric_col].mean(skipna=True), 77777: merged_df[numeric_col].mean(skipna=True), "77777": merged_df[numeric_col].mean(skipna=True)})

    #ensure category types are str
    categorized_cols = country_categorized_df[key].select_dtypes(include=['category']).columns
    for col in categorized_cols:
        country_categorized_df[key][col] = country_categorized_df[key][col].astype(str)

# When there is a NaN (numeric):
    #
for key, df in country_categorized_df.items():
    df.fillna(-99999, inplace=True)


#for country in countries:
#        country_categorized_df[country][country_categorized_df[country].select_dtypes(include=['object']).columns]  = country_categorized_df[country].select_dtypes(include=['object']).replace('nan', 'puigbuaer')


# Set NumPy to print all elements of an ndarray
#np.set_printoptions(threshold=np.inf)

categorical_boolean_array = (country_categorized_df["US"].dtypes == 'object').values
print(len(categorical_boolean_array))

'''
X = np.asarray(country_categorized_df["US"].iloc[0:2, :])
test = gower.gower_matrix(X)
#test = gower_distance(country_categorized_df["US"])
#test = gower_matrix(country_categorized_df["US"], categorical_boolean_array)
pd.set_option('display.max_columns', None)
print(country_categorized_df["US"].iloc[0:2, :])
print(test)
print(country_categorized_df["US"].isna().sum().sum())
'''

for key, val in country_categorized_df.items():
    X = np.asarray(country_categorized_df[key])
    gower_result = gower.gower_matrix(X)
    pd.set_option('display.max_columns', None)
    print(f"country: {key}")
    print(gower_result)
    print(f"mean: {np.mean(gower_result)}")