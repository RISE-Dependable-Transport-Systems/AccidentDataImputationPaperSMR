from ollama import generate
import pandas as pd
import pprint
import argparse
import os
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
import json


def save_combined_output(prompt: str, results: list, caseID: str, loop: int):
    path = f"../llm_output_loop/{caseID}"

    if not os.path.exists(path):
        os.makedirs(path)

    prompt_path = os.path.join(path, "prompt.txt")
    if not os.path.exists(prompt_path):
        with open(prompt_path, "w") as f:
            f.write(prompt)

    combined_file = os.path.join(path, f"{loop}_responses.json")
    with open(combined_file, "w") as f:
        json.dump(results, f, indent=2)


class UsedVariablesAndWeights(BaseModel):
    concise_explanation: str
    used_variable: str
    weight: float


class Output(BaseModel):
    determined_value: int
    explaination: str
    confidence: float
    variables_and_weights: List[UsedVariablesAndWeights]


def prompt_llm(model: str, caseID: str, var: str, prompt: Optional[str] = None, loop: int = 1):
    accident = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_ACCIDENT_OG.csv")
    participant = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_PARTICIPANT_OG.csv")
    safety = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_SAFETYSYSTEM_OG.csv")
    occupant = pd.read_csv(f"/dataSSD/iGLAD/2023/Processed_csv/{caseID}_OCCUPANT_OG.csv")

    missing_value = var
    categories = {}
    include_category = ""

    if missing_value == "Vehicle make" or missing_value == "Road type":
        codes = pd.read_excel("/dataSSD/iGLAD/2023/Codes.xlsx")
        if missing_value == "Vehicle make":
            categories = codes["VEHMAKE Description"]
        elif missing_value == "Road type":
            clean_codes = codes.dropna(subset=["ROADTYPE Code", "ROADTYPE Description"])
            categories = dict(zip(clean_codes["ROADTYPE Code"], clean_codes["ROADTYPE Description"]))
        include_category = f"- When inferring the value for this variable, select only from this list: {categories}"

    if prompt is None:
        prompt = f"""
*Role*
You are an expert in accident data analysis.

*Task*
Analyze the accident dataset provided and determine the missing {missing_value}.
Your analysis should involve:
- Identifying which variables are most relevant to estimating the missing value.
- Quantifying the contribution of each relevant variable.
{include_category}

*Data*
Accident data:
{accident.to_json(orient='records')}

*Structured Output Requirements*
determined_value: Provide only the numeric code that represents the most likely value for the missing value in the {missing_value} column.
explaination: Provide the description for the determined numeric code.
confidence: specify a confidence percentage in the determined_value imputation
used_variable: denote the variable from the provided data used for the imputation, ensure this value is just related to one variable.
weight: Assign a weight (0-1) for the used_variable representing its relative contribution in the imputation of the determined_value. All weights should add up to 1
concise_explanation: Briefly justify the assigned weight with clear reasoning.
"""

    pprint.pp(f"""
        Running model: {model} with prompt: {prompt}
    """)

    all_results = []

    for i in range(loop):
        try:
            print(f"Iteration: {i}")
            response = generate(
                model=model,
                prompt=prompt,
                format=Output.model_json_schema()
            )
            parsed = json.loads(response['response'])
            all_results.append({
                "iteration": i,
                "response": parsed
            })
        except Exception as e:
            all_results.append({
                "iteration": i,
                "error": str(e),
                "raw_response": response.get('response', '') if isinstance(response, dict) else str(response)
            })
            print("failed")
    save_combined_output(prompt, all_results, caseID, loop)


def handle_arguments():
    parser = argparse.ArgumentParser(description="Process parameters")
    parser.add_argument("-m", "--model", type=str, required=True, help="Model to use. Refer to Ollama docs.")
    parser.add_argument("-p", "--prompt", type=str, required=False, help="Optional prompt override.")
    parser.add_argument("-c", "--case", type=str, required=False, help="Defines the caseID.")
    parser.add_argument("-l", "--loop", type=int, required=False, default=1, help="Number of LLM runs.")
    parser.add_argument("-v", "--var", type=str, required=True, help="Variable to impute.")
    return parser.parse_args()


arguments = handle_arguments()
now = datetime.now()
time_str = now.strftime('%d%m%Y%H:%M:%S')
prompt_llm(arguments.model, arguments.case, arguments.var, arguments.prompt, arguments.loop)
