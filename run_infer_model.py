from ollama import generate
import pandas as pd
import pprint
import argparse
import xml.etree.ElementTree as ET
import os
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
import json
import numpy as np

"""
From the docs:
https://github.com/deepseek-ai/DeepSeek-R1

We recommend adhering to the following configurations when utilizing the DeepSeek-R1 series models, including benchmarking, to achieve the expected performance:

    Set the temperature within the range of 0.5-0.7 (0.6 is recommended) to prevent endless repetitions or incoherent outputs.
    Avoid adding a system prompt; all instructions should be contained within the user prompt.
    For mathematical problems, it is advisable to include a directive in your prompt such as: "Please reason step by step, and put your final answer within \boxed{}."
    When evaluating model performance, it is recommended to conduct multiple tests and average the results.

"""


def load_routes(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()
    return ET.tostring(root, encoding='utf-8').decode('utf-8')

def load_data(caseID):
    return (pd.read_csv(f"./{caseID}/{caseID}_Accident.csv"), pd.read_csv(f"./{caseID}/{caseID}_Occupant.csv"), pd.read_csv(f"./{caseID}/{caseID}_Participant.csv"), pd.read_csv(f"./{caseID}/{caseID}_Safety_System.csv"))

    '''
    csv_fileA = pd.read_csv(f"./{caseID}/{caseID}_Accident.csv")
    csv_fileB = pd.read_csv(f"./{caseID}/{caseID}_Occupant.csv")
    csv_fileC = pd.read_csv(f"./{caseID}/{caseID}_Participant.csv")
    csv_fileD = pd.read_csv(f"./{caseID}/{caseID}_Safety_System.csv")
    road_map = load_xodr("./road_map.xodr")

    csv_textA = csv_fileA.to_string(index=False)
    csv_textB = csv_fileB.to_string(index=False)
    csv_textC = csv_fileC.to_string(index=False)
    csv_textD = csv_fileD.to_string(index=False)
    '''


def save_response(prompt, llm_response: str, model: str, loop_count: int, caseID: str):
    mode  = "w" if not os.path.exists(file_name) else "a"

    path = f"../llm_output/{caseID}/{time_str}" # Save data outside of the repo

    if not os.path.exists(path):
        os.makedirs(path)

    if not os.path.exists(f"{path}/prompt"):
        with open(f"{path}/prompt", mode) as f:
            f.write(f"{prompt}\n")

    try:
        response_json = json.loads(llm_response)
        with open(f"{path}/response_{loop_count}.json", "w") as f:
            json.dump(response_json, f)
    except:
        with open(f"{path}/response_{loop_count}", "w") as f:
            f.write(llm_response)


class UsedVariablesAndWeights(BaseModel):
    concise_explanation: str
    used_variable: str
    weight: float

class Output(BaseModel):
    determined_value: str
    confidence: float
    variables_and_weights: list[UsedVariablesAndWeights]


class OutputGPS(BaseModel):
    determined_value_1: float
    determined_value_2: float
    confidence: float
    variables_and_weights: list[UsedVariablesAndWeights]

def to_native(val):
    if pd.isnull(val):
        return None
    elif isinstance(val, (np.generic, np.ndarray)):
        return val.item()
    return val

def prompt_llm(model: str, caseID: str, var: str, prompt: Optional[str] = None, loop: int = 1):

    #csv_textA, csv_textB, csv_textC, csv_textD = load_data(caseID)
    #routes = load_routes("./RoutesAtExample3.xosc")

    accident = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT.csv")
    participant = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT.csv")
    safety = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_SAFETYSYSTEM_OG.csv")
    missing_value = var
    determined_value_1 = f"determined_value: Provide the most likely value range for the missing value in the {missing_value} column. The range should span 10 km/h. Only return the minimum and maximum values of the range (e.g., [min, max])."
    determined_value_2 = ""
    conjunction = ""
    missing_value_2 = ""
    if var == "GPS latitude":
        conjunction = "and"
        missing_value_2 = "GPS longitude"
        determined_value_1 = f"determined_value_1: Provide the most likely value for the null in the {missing_value} column."
        determined_value_2 = f"determined_value_1: Provide the most likely value for the null in the {missing_value_2} column."

    categories = {}
    include_category = ""
    # Check in replacement log for case
    # We want one table to give the model with vars of interest
    # We need to give the model correct participant data from the participant table
        # Need to know which participant we are inferring for.
    # We need to make sure that input from for the model is the same as before.
        # looks like: [{key: val, key: val}]
    # add accident desc.
    # if need var from participant data, we puty the variable: partcipant_1: , partiicpant2: in same dict. 
    #limited_data = {}
    row = accident.iloc[0]
    if safety.empty:
       safety["SYSTYPE"] = "Antilock brake system (ABS)" 

    row2 = safety.iloc[0]

    if missing_value == "Primary collision - collision speed ":
        participant_number = -1
        with open('./Primary_collision-collision_speed_replacement_log.json', 'r') as file:
            data = json.load(file)
        participant_number = data[caseID]["participant"]
        filtered_data = participant[participant["Participant number"] == participant_number]
        
        limited_data = [{
            "Road speed limit": to_native(filtered_data["Road speed limit"].iloc[0]),
            "Primary collision - driving speed": to_native(filtered_data["Primary collision - driving speed"].iloc[0]),
            "DELTAV1": to_native(filtered_data["DELTAV1"].iloc[0])
        }]
        limited_data = [{
            "Member year": to_native(row["MEMYEAR"]),
            "Year of accident": to_native(row["YEAR"]),
            "Safety system type": to_native(row2["SYSTYPE"])
        }]
        
    elif missing_value == "Road type":
        
        limited_data = [{
            "Member year": to_native(row["MEMYEAR"]),
            "Year of accident": to_native(row["YEAR"]),
            "Weekday": to_native(row["WDAY"]),
            "Safety system type": to_native(row2["SYSTYPE"])
        }]
                                
        #for index, row in participant.iterrows():
        #    partnr = row["Participant number"]
        #    limited_data[0][f"Road speed limit - participant_{partnr}"] = to_native(row["Road speed limit"])

    if missing_value == "Road type":
        codes = pd.read_excel("/dataSSD/iGLAD/2023/Codes.xlsx")
        clean_codes = codes.dropna(subset=["ROADTYPE Code", "ROADTYPE Description"])
        categories = dict(zip(clean_codes["ROADTYPE Code"], clean_codes["ROADTYPE Description"]))
        include_category = f"- When inferring the value for this variable, select only from this list: {categories}"
        determined_value_1 = f"determined_value: Provide a specific road type that represents the null value in the {missing_value} column."
    
    limits = {} # Dict of variables to use and weights for them

    if missing_value == "Road type":
        limits = {"Accident description": 0.279669763, "LOCATION": 0.266769866, "Road speed limit": 0.232714138, "Collision type": 0.110939112, "Road surface type": 0.109907121} # Dict of variables to use and weights for them
        # 0.542
        # 0.517
        # 0.451
        # 0.215
        # 0.213
        # sum = 1.938
        # 0.279669763
        # 0.266769866
        # 0.232714138
        # 0.110939112
        # 0.109907121
    elif missing_value == "Primary collision - collision speed":
        limits = {"Primary collision - driving speed": 0.642576591, "Road speed limit": 0.191673213, "DELTAV1": 0.165750196,} # Dict of variables to use and weights for them
        # 0.818
        # 0.244
        # 0.211
        # sum = 1.273
        # 0.818/1.273 = 0.642576591
        # 0.244/1.273 = 0.191673213
        # 0.211/1.273 = 0.165750196
        # sum = 
    elif "GPS" in missing_value:
        limits = {"Accident description": 0.8, "Country": 0.1, "LOCATION": 0.1}
        # 0.8
        # 0.1
        # 0.1
    accident_description = {"Accident description": accident["Accident description"].iloc[0]}
    if prompt is None:
        prompt =  f"""

    *Role*
    You are an expert in accident data analysis.

    *Task*
    Analyze the accident dataset provided and determine the missing {missing_value} {conjunction} {missing_value_2}.
    Your analysis should involve:
    - Identifying which variables are most relevant to estimating the missing value.
    - Quantifying the contribution of each relevant variable.

    *Accident Data*
    {accident.to_json(orient="records")}
    *Participant Data*
    {participant.to_json(orient="records")}

    *Structured Output Requirements*
    {determined_value_1}
    {determined_value_2}
    confidence: specify a confidence percentage in the determined_value imputation
    used_variable: denote the variable from the provided data used for the imputation, ensure this value is just related to one variable.
    weight: Assign a weight (0-1) for the used_variable representing its relative contribution in the imputation of the determined_value. All weights should add up to 1
    concise_explanation: Briefly justify the assigned weight with clear reasoning.

        """

    pprint.pp(f"""
        Running model: {model} with prompt: {prompt}
    """)

    for i in range(loop):
        if var == "GPS longitude" or var == "GPS latitude":
            output_format = OutputGPS.model_json_schema()
        else:
            output_format = Output.model_json_schema()
        response = generate(
            model=model,
            prompt= prompt,
            format=output_format
        )
        print(response)
        response = response['response']

        print(response)
        save_response(prompt, response, model, i, caseID)

def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-m", "--model", type=str, help="Model to use. Refer to Ollama docs to see which models are available", required=True)
    parser.add_argument("-p", "--prompt", type=str, help="Can be used to replace the default prompt defined inside the script.", required=False)
    parser.add_argument("-c", "--case", type=str, help="Defines the caseID to be provided for the LLM", required=False)
    parser.add_argument("-l", "--loop", type=int, help="Defines the number of times the LLM should be run", required=False, default=1)
    parser.add_argument("-v", "--var", type=str, help="Defines the variable for the LLM to impute", required=True)

    return parser.parse_args()

arguments = handle_arguments()

now = datetime.now()
time_str =  now.strftime('%d%m%Y%H:%M:%S')
file_name = f"{arguments.model}-{time_str}"
prompt_llm(arguments.model, arguments.case, arguments.var, arguments.prompt, arguments.loop)
