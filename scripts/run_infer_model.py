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
road_types = {
    "tags": {
        "motorway":        "Major controlled-access highway for long-distance traffic",
        "motorway_link":   "Short link road leading to or from a motorway",
        "trunk":           "Important road connecting large towns and cities",
        "trunk_link":      "Short link to connect or exit a trunk road",
        "primary":         "Primary route between large towns",
        "primary_link":    "Short link to connect or exit a primary road",
        "secondary":       "Secondary route of regional importance",
        "secondary_link":  "Short link to connect or exit a secondary road",
        "tertiary":        "Tertiary road connecting smaller towns or villages",
        "tertiary_link":   "Short link to connect or exit a tertiary road",
        "unclassified":    "Minor public road; doesn’t fit into higher classifications",
        "residential":     "Street primarily for access to residences",
        "living_street":   "Street designed for pedestrian priority; very low vehicle speeds",
        "service":         "Low-capacity access road, parking aisle, driveway, or alley",
        "track":           "Rural or agricultural road, usually unpaved",
        "path":            "Unspecified path for non-motorized use; may include walking, cycling, or animals",
        "footway":         "Path dedicated to pedestrian use only",
        "cycleway":        "Path dedicated to cyclists",
        "pedestrian":      "Area or street designated for pedestrians only",
        "steps":           "Stairway for pedestrian use",
        "main road":       "General term for high-capacity roads like arterials or highways",
        "primary road":    "Main route between major towns; similar to primary in OSM",
        "major arterial":  "High-volume road within urban settings; links major areas",
        "trunk road":      "Another term for major intercity routes (like 'trunk' in OSM)",
        "A-road (UK)":     "Major UK road classification below motorways; comparable to trunk/primary",
        "highway (urban)": "High-capacity urban road; often multilane and signalized",
        "urban freeway":   "Controlled-access highway within a city",
        "secondary road":  "Lower-priority arterial; serves regional/local traffic",
        "minor arterial":  "Arterial road with less traffic capacity than a primary/major arterial",
        "secondary highway": "Secondary-level intercity road",
        "major collector": "Intermediate road collecting from local streets, feeding arterials",
        "B-road (UK)":     "UK secondary route; typically narrower and slower than A-roads",
        "collector road":  "Street that connects local roads to arterials",
        "feeder road":     "Another term for collector road; channels traffic to major roads",
        "neighborhood collector": "Collector road serving a residential area",
        "distributor road": "Connects local roads to arterials in a neighborhood grid",
        "tertiary road":   "Small interconnecting street for local circulation",
        "access road":     "Small road used primarily to reach properties",
        "neighborhood street": "Local residential street within a neighborhood",
        "tertiary/local road": "Blended category for smaller local or tertiary roads",
        "local street":    "Street primarily for direct property access",
        "parking lot":     "Area for vehicle storage; not used for through traffic",
        "parking area":    "Zone designated for parking vehicles",
        "vehicle storage area": "Another term for parking area or parking lot",
        "parking facility": "Structure or open space for organized vehicle parking",
        "off-street parking": "Parking not located directly on the road itself",
        "gated road":      "Access-controlled road, often private or limited to residents",
        "non-public road": "Road not maintained for general public use",
        "restricted access road": "Road where entry is controlled or limited",
        "private drive":   "Driveway or road owned by individuals or institutions",
        "internal road (e.g., campus/industrial)": "Private circulation road within facilities",
        "sidewalk":        "Path adjacent to a street for pedestrian use",
        "pedestrian path": "Generic term for walking routes not adjacent to roads",
        "walkway":         "Synonym for footpath or sidewalk",
        "pavement (UK)":   "UK term for sidewalk",
        "bike path":       "Path primarily designated for bicycle use",
        "shared use path": "Mixed-use path for bikes, pedestrians, and possibly others",
        "greenway":        "Scenic or recreational corridor for non-motorized travel",
        "trail":           "Off-road path, typically for recreation or non-vehicular travel",
        "multi-use path":  "Path designed to accommodate multiple non-motorized users",
        "shared space":    "Street or area with little/no separation between vehicles and pedestrians",
        "play street":     "Temporarily or permanently closed road for child play",
        "woonerf":         "Dutch concept for shared space street, cars allowed but at walking pace",
        "pedestrian-priority zone": "Zone where pedestrians have priority over vehicles",
        "home zone":       "Residential street where pedestrians and play take priority",
        "dirt road":       "Unpaved road composed of native soil",
        "gravel road":     "Unpaved road surfaced with gravel",
        "unpaved road":    "Generic term for roads without asphalt or concrete surface",
        "earth track":     "Path or road with bare soil, usually informal or rural",
        "country road":    "Rural road with low traffic volume; may be unsealed",
        "forest road":     "Road providing access to forestry or wilderness areas",
    }
}

road_type_equivalents = {
    "1": [
        "main road", "primary road", "major arterial", "trunk road", "A-road (UK)", "highway (urban)", "urban freeway",
        "motorway", "motorway_link", "trunk", "trunk_link"
    ],
    "2": [
        "secondary road", "minor arterial", "secondary highway", "major collector", "B-road (UK)",
        "primary", "primary_link", "secondary", "secondary_link"
    ],
    "3": [
        "collector road", "feeder road", "neighborhood collector", "distributor road", "tertiary road",
        "tertiary", "tertiary_link", "unclassified"
    ],
    "4": [
        "residential street", "access road", "neighborhood street", "tertiary/local road", "local street",
        "residential", "living_street", "unclassified", "service"
    ],
    "5": [
        "parking lot", "parking area", "vehicle storage area", "parking facility", "off-street parking",
        "service"  
    ],
    "6": [
        "gated road", "non-public road", "restricted access road", "private drive", "internal road (e.g., campus/industrial)",
        "residential", "service", "track", "unclassified", "tertiary"  
    ],
    "7": [
        "sidewalk", "pedestrian path", "footway", "walkway", "pavement (UK)",
        "pedestrian", "path", "steps"
    ],
    "8": [
        "bike path", "cycleway", "shared use path", "greenway", "trail", "multi-use path",
        "path", "track"
    ],
    "9": [
        "shared space", "play street", "living street", "woonerf", "pedestrian-priority zone", "home zone",
        "living_street", "residential" 
    ],
    "10": [
        "dirt road", "gravel road", "unpaved road", "earth track", "country road", "forest road",
        "track", "service", "unclassified", "residential", "tertiary"  
    ]
}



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
    determined_value: float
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
    
    missing_value = var
    determined_value_1 = f"determined_value: Provide the most likely value for the null in the {missing_value} column."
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
    limited_data = {}
    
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
        
    elif missing_value == "Road type":
        row = accident.iloc[0]
        limited_data = [{
            "Acciden description": to_native(row["Accident description"]),
            "Location": to_native(row["LOCATION"]),
            "Road surface type": to_native(row["Road surface type"])
        }]
                                
        for index, row in participant.iterrows():
            partnr = row["Participant number"]
            limited_data[0][f"Road speed limit - participant_{partnr}"] = to_native(row["Road speed limit"])
        
        #codes = pd.read_excel("/dataSSD/iGLAD/2023/Codes.xlsx")
        #clean_codes = codes.dropna(subset=["ROADTYPE Code", "ROADTYPE Description"])
        #categories = dict(zip(clean_codes["ROADTYPE Code"], clean_codes["ROADTYPE Description"]))
    #include_category = f"- When inferring the value for this variable, select only from this list: {categories}"
    determined_value_1 = f"determined_value: Provide only the numeric key from the mappping that represents the most likely value for the null in the {missing_value} column."
    


    if prompt is None:
        prompt =  f"""

    *Role*
    You are an expert in accident data analysis.

    *Road type Information*
    Use the following road type information to select a roadtype:
    {road_types}

    *Road type mappings*
    Use the following mapping of the road type to output the correct category    
    {road_type_equivalents}

    *Task*
    Analyze the accident dataset provided and determine the missing {missing_value} .
    Your analysis should involve:
    - Identifying which variables are most relevant to estimating the missing value.
    - Quantifying the contribution of each relevant variable.
    - Use the road type mappings as the output

    *Accident Data*
    {accident.to_json(orient="records")}

    *Participant Data*
    {participant.to_json(orient="records")}

    *Structured Output Requirements*
    {determined_value_1}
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