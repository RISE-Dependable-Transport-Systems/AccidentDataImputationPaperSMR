import os
import pandas as pd

sheets = ["Accident", "Participant", "Occupant", "Safety System"]

dataframe = pd.read_excel("../Modified_IGLAD_data_for_PCM_Example_cases.xlsx", sheet_name=sheets, header=0)

os.makedirs("../Processed_excel", exist_ok=True)
os.makedirs("../Processed_csv", exist_ok=True)

first_sheet_df = next(iter(dataframe.values()))

unique_Ids = first_sheet_df['Case number'].unique().tolist()

print(unique_Ids)
for id in unique_Ids:
    new_dataframe = {}

    for sheet, df in dataframe.items():
        new_dataframe[sheet] = df[df["Case number"] == id]

    output_excel_file = f"../Processed_excel/{id}_OG.xlsx"
    with pd.ExcelWriter(output_excel_file) as writer:
        for sheet_name, filtered_df in new_dataframe.items():
            filtered_df.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"Excel file saved: {output_excel_file}")

    for sheet_name, filtered_df in new_dataframe.items():
        output_csv_file = f"../Processed_csv/{id}_{sheet_name}_OG.csv"
        filtered_df.to_csv(output_csv_file, index=False)
        print(f"CSV file saved: {output_csv_file}")