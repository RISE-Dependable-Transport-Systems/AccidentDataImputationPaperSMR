from ollama import generate
import pandas as pd
import pprint
import argparse
import xml.etree.ElementTree as ET
import os
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
import json


def save_response(prompt, llm_response: str, caseID: str):
    mode  = "w" if not os.path.exists(file_name) else "a"

    path = f"../llm_output_GPS/{caseID}/{time_str}" # Save data outside of the repo

    if not os.path.exists(path):
        os.makedirs(path)

    if not os.path.exists(f"{path}/prompt"):
        with open(f"{path}/prompt", mode) as f:
            f.write(f"{prompt}\n")

    try:
        response_json = json.loads(llm_response)
        with open(f"{path}/response.json", "w") as f:
            json.dump(response_json, f)
    except:
        with open(f"{path}/response", "w") as f:
            f.write(llm_response)


class Output(BaseModel):
    street_names: List[str]
    confidence: float
    case_number: str
    GPS_unknown: bool


def prompt_llm(model: str, caseID: str, prompt: Optional[str] = None, loop: int = 1):

    case_ids = pd.read_excel(f"/dataSSD/iGLAD/2023/Case_IDs.xlsx")
    case_ids = case_ids.squeeze()
    print(len(case_ids))
    for case in case_ids:
        try:
            accident = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID.to_string()}_ACCIDENT_OG.csv")
        
            if prompt is None:
                prompt =  f"""

            *Role*
            You are an expert in accident data analysis.

            *Task*
            Analyze the accident dataset provided and for each case (idendified by CASENR), determine whether the variable accident description contains any street names.
            Your analysis should involve:
            - Identify which cases have an unknown value ('99999' or 'unknown') for GPSLAT.
            - Determine if street names exist in the accident description (ACCDESC) and if so, extract them.
            - Ensure the extracted street names are actually streets and not directions or road descriptions.

            *Data*
            Accident data:
            {accident.to_json()}

            *Structured Output Requirements*
            Street names: Provide a list of street names extracted from the accident description.
            Confidence: Provide a value representing how likely it is that the extracted names are actual street names, alernatively
            a value representing the confidence that there are no street names (all results must have a confidence value).
            Case number: Provide the case number where the streets were extracted from.
            GPS unknown: True if either GPS variable is unknown, false if not.
                """

            pprint.pp(f"""
                Running model: {model} with prompt: {prompt}
            """)

            response = generate(
                model=model,
                prompt= prompt,
                format=Output.model_json_schema()
            )
            print(response)
            response = response['response']

            print(response)
            save_response(prompt, response, caseID)
        except FileNotFoundError:
            print(f"Case file for '{case}' not found.")
        except Exception as e:
            print(f"An error occurred for case '{case}': {e}")

def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-m", "--model", type=str, help="Model to use. Refer to Ollama docs to see which models are available", required=True)
    parser.add_argument("-p", "--prompt", type=str, help="Can be used to replace the default prompt defined inside the script.", required=False)

    return parser.parse_args()

arguments = handle_arguments()

now = datetime.now()
time_str =  now.strftime('%d%m%Y%H:%M:%S')
file_name = f"{arguments.model}-{time_str}"
prompt_llm(arguments.model, arguments.prompt)