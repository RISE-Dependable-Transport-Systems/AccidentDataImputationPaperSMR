from ollama import generate
import pandas as pd 
import pprint 
"""
From the docs:
https://github.com/deepseek-ai/DeepSeek-R1

We recommend adhering to the following configurations when utilizing the DeepSeek-R1 series models, including benchmarking, to achieve the expected performance:

    Set the temperature within the range of 0.5-0.7 (0.6 is recommended) to prevent endless repetitions or incoherent outputs.
    Avoid adding a system prompt; all instructions should be contained within the user prompt.
    For mathematical problems, it is advisable to include a directive in your prompt such as: "Please reason step by step, and put your final answer within \boxed{}."
    When evaluating model performance, it is recommended to conduct multiple tests and average the results.

"""

csv_fileA = pd.read_csv("../Processed_csv/first_case/20IN0027_Accident.csv")
csv_fileB = pd.read_csv("../Processed_csv/first_case/20IN0027_Occupant.csv")
csv_fileC = pd.read_csv("../Processed_csv/first_case/20IN0027_Participant.csv")
csv_fileD = pd.read_csv("../Processed_csv/first_case/20IN0027_Safety_System.csv")

csv_textA = csv_fileA.to_string(index=False)
csv_textB = csv_fileB.to_string(index=False)
csv_textC = csv_fileC.to_string(index=False)
csv_textD = csv_fileD.to_string(index=False)

pprint.pp( f"""
            Accident data: {csv_textA}
            Participant data: {csv_textB}
            Occupant data: {csv_textC}
            Safety System data: {csv_textD}

            Please look at everything under Accident data, Participant data,
            Occupant data, and Safety System data and use it to create an openSCENARIO xml
            file for me. Use this data to fill in details in the xml. There are
            no constraints. Do not make up any values, only use csv data as all
            you need is there.
            """

)


def prompt_llm():
    response = generate(
        model='llama3:8b', 
        prompt= f"""
            Accident data: {csv_textA}
            Participant data: {csv_textB}
            Occupant data: {csv_textC}
            Safety System data: {csv_textD}

            Please take this data,  and convert it into an openSCENARIO xml
            file for me. Use this data to fill in details in the xml. I want you 
            to generate the xml file accurately and using the information in the
            csv files I provide you with.

        """
    )
    print(response['response'])

prompt_llm()


