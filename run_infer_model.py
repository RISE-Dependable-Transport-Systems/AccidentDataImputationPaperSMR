from ollama import generate
import pandas as pd
import pprint
import argparse
import xml.etree.ElementTree as ET
import os
from datetime import datetime
from pandasai import SmartDataframe
from langchain_ollama import OllamaLLM

"""
From the docs:
https://github.com/deepseek-ai/DeepSeek-R1

We recommend adhering to the following configurations when utilizing the DeepSeek-R1 series models, including benchmarking, to achieve the expected performance:

    Set the temperature within the range of 0.5-0.7 (0.6 is recommended) to prevent endless repetitions or incoherent outputs.
    Avoid adding a system prompt; all instructions should be contained within the user prompt.
    For mathematical problems, it is advisable to include a directive in your prompt such as: "Please reason step by step, and put your final answer within \boxed{}."
    When evaluating model performance, it is recommended to conduct multiple tests and average the results.

"""


#def load_routes(file_path):
#    tree = ET.parse(file_path)
#    root = tree.getroot()
#    return ET.tostring(root, encoding='utf-8').decode('utf-8')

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


def save_response(llm_response, model: str, loop_count: int):
    mode  = "w" if not os.path.exists(file_name) else "a"

    with open(file_name, mode) as f:
        f.write(f"Response {loop_count}:\n")
        f.write(llm_response)
        f.write("\n")


def prompt_llm(model: str, caseID: str, prompt: str | None = None, loop: int = 1):

    #csv_textA, csv_textB, csv_textC, csv_textD = load_data(caseID)
    #routes = load_routes("./RoutesAtExample3.xosc")
    accident_data = pd.read_excel(f"./{caseID}/21DE0030.xlsx")

    llm = OllamaLLM(model=model, temperature=0.5)
    df = SmartDataframe(accident_data, config={"llm":llm})

    if prompt is None:
        prompt = f"""
    *Role*
    You are an expert in accident data analysis.

    *Task*
    Analyze the accident dataset provided in the data section and determine the missing values, street names. Your analysis should involve identifying which variables are most relevant to calculating these values and quantifying the contribution of each.

    *Output Requirements*
    Determined values: Include the determined output for the missing value
    Variables List: A list of the variables used in the analysis.
    Weights: For each variable, assign a weight that represents its relative contribution to determining the missing value
    Rationale: A concise, one-sentence explanation justifying the assigned weights.
    Please ensure your response is clear, well-structured, and adheres to the format outlined above.

        """
    pprint.pp(f"""
        Running model: {model} with prompt: {prompt}
    """)

    for i in range(loop):
        #response = generate(
#            model=model,
#            prompt= prompt)

        response = df.chat(prompt)

        print(response.to_string())
        save_response(response.to_string(), model, i)

def handle_arguments():

    parser = argparse.ArgumentParser(description="Process parameters")

    parser.add_argument("-m", "--model", type=str, help="Model to use. Refer to Ollama docs to see which models are available", required=True)
    parser.add_argument("-p", "--prompt", type=str, help="Can be used to replace the default prompt defined inside the script.", required=False)
    parser.add_argument("-d", "--data", type=str, help="Defines the caseID to be provided for the LLM", required=True)
    parser.add_argument("-l", "--loop", type=int, help="Defines the number of times the LLM should be run", required=False, default=1)

    return parser.parse_args()

arguments = handle_arguments()

now = datetime.now()
file_name = f"{arguments.model}-{now.strftime('%d%m%Y%H:%M:%S')}"
prompt_llm(arguments.model, arguments.data, arguments.prompt, arguments.loop)
