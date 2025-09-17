import pandas as pd

DATA = "./AccidentData/IGLAD_PCM_3_Example_cases/IGLAD_data_for_PCM_Example_cases.xlsx"

def combine_sheets():
    separate_sheets = []
    with pd.ExcelFile(DATA) as excel_file:

        sheets = excel_file.sheet_names
        df_combined_sheets = pd.DataFrame()

        df_sheets = [excel_file.parse(sheet_name=sheet, header=2) for sheet in sheets]
        df_combined_sheets = pd.concat(df_sheets, ignore_index=True, axis=0)

        df_combined_sheets.to_excel('./combined_sheets.xlsx')


combine_sheets()
