from typing import Any, List
import pandas as pd
from pydantic import BaseModel
import pyreadstat
import re

AGENT_POPULATION = []
EVENT_QUEUE = []


'''
You are a Female, 60 years old person. 
You live in AD: Andorra la Vella, Andorra. 
Your town has a population of 20,000-50,000, is classified as a Capital city, is considered Urban. 
You are an immigrant to this country (born outside this country) born in Spain. 
Your citizenship status is “Not, I am not a citizen of this country”. 
Your native language is Spanish; Castilian. 
Your ethnicity/race is AD: Caucasian white. 
You don’t have any religious beliefs. 
You are Married and have 2 children. 
Your highest education level is Upper secondary education (ISCED 3), 
your father’s education level is Upper secondary education (ISCED 3), 
your mother’s education level is Upper secondary education (ISCED 3), 
your spouse’s education level is Upper secondary education (ISCED 3). 
You are Full time (30 hours a week or more) working as Sales (for example: sales manager, shop owner, shop assistant, insurance agent, buyer) 
in the Private business or industry sector. 
Your spouse is Full time (30 hours a week or more). 
Your father’s occupation was Semi-skilled worker (for example: bricklayer, bus driver, cannery worker, carpenter, sheet metal worker, baker), 
your mother’s occupation was Farm worker (for example: farm labourer, tractor driver). 
Your father is Immigrant born in Spain. Your mother is Immigrant born in Spain. 
You are not the main income earner in your household. 
Your financial situation: Spent some savings and borrowed money. 
You consider yourself to be Lower middle class. 
On a scale of 1-10, You place your household income at level 5.
'''

class Agent(BaseModel):
    static_profile: List[str] # persistent traits
    
    # Internal Status
    memory: Any
    beliefs: List[str]
    goals: List[str]
    
    # External Status
    features: List[Any] # e.g. location, social connections
    
class Environment(BaseModel):
    # Static Components
    pass
    
    # Dynamic Components

class Event(BaseModel):
    pass

class EventQueue(BaseModel):
    events: List[Event]

LABELS: dict[Any, Any] = {}

def render(r):  # r = row of codes, LABELS[r[var) = value label for r[var]
    s = []
    s.append(f"You are a {LABELS[r['Q260']]}, {r['Q262']} years old person.")
    s.append(f"You live in {LABELS[r['N_REGION_WVS']]}, {LABELS[r['B_COUNTRY']]}.")
    s.append(f"Your town has a population of {LABELS[r['G_TOWNSIZE']]}, is classified as a "
             f"{LABELS[r['H_SETTLEMENT']]}, is considered {LABELS[r['H_URBRURAL']]}.")
    if r['Q263'] == 2:
        s.append(f"You are {LABELS[r['Q263']]} born in {LABELS[r['Q266']]}.")
    else:
        s.append(f"You are born in this country.")          # guess for the native branch
    s.append(f"Your citizenship status is \u201c{LABELS[r['Q269']]}\u201d.")
    s.append(f"Your native language is {LABELS[r['Q272']]}.")
    s.append(f"Your ethnicity/race is {LABELS[r['Q290']]}.")
    s.append("You don\u2019t have any religious beliefs." if r['Q289'] == 0
             else f"Your religion is {LABELS[r['Q289']]}.")          # guess for the other branch
    s.append(f"You are {LABELS[r['Q273']]} and have {r['Q274']} children.")
    s.append(f"Your highest education level is {LABELS[r['Q275']]}, "
             f"your father\u2019s education level is {LABELS[r['Q278']]}, "
             f"your mother\u2019s education level is {LABELS[r['Q277']]}, "
             f"your spouse\u2019s education level is {LABELS[r['Q276']]}.")
    s.append(f"You are {LABELS[r['Q279']]} working as {LABELS[r['Q281']]} in the {LABELS[r['Q284']]} sector.")
    s.append(f"Your spouse is {LABELS[r['Q280']]}.")                 # + " working as {Q282}" if valid
    s.append(f"Your father\u2019s occupation was {LABELS[r['Q283']]}, "
             f"your mother\u2019s occupation was {LABELS[r['<mother_occ>']]}.")
    s.append(f"Your father is {LABELS[r['Q265']]} born in {LABELS[r['Q268']]}. "
             f"Your mother is {LABELS[r['Q264']]} born in {LABELS[r['Q267']]}.")
    s.append("You are the main income earner in your household." if r['Q285'] == 1
             else "You are not the main income earner in your household.")
    s.append(f"Your financial situation: {LABELS[r['Q286']]}.")
    s.append(f"You consider yourself to be {LABELS[r['Q287']]}.")
    s.append(f"On a scale of 1-10, You place your household income at level {r['Q288']}.")
    return " ".join(s)

def clean_label(label):
    return re.sub(r"\{[^}]*\}\s*$", "", str(label)).strip()

def read_labels(spss_path="WVS_Cross-National_Wave_7_spss_v6_0.sav"):
    _, meta = pyreadstat.read_sav(spss_path, metadataonly=True)
    return {value: {int(key): clean_label(label) for key, label in meta.items()} 
           for value, meta in meta.variable_value_labels.items()}


def parse_agent_description(file_path="WVS_Cross-National_Wave_7_csv_v6_0.csv"):
    df = pd.read_csv(file_path)
    
    profiles = []
    for idx, row in df.iterrows():
        profile = render(row)
        profiles.append(profile)
        if idx > 10:
            break

    return profiles

def main():
    
    ## Initialization
    # Input: Dataset Seed (e.g.: WVS Data)
    # Output: Agent State, Environment State, Event Queue
    
    global LABELS
    LABELS = read_labels()
    profiles = parse_agent_description()
    
    ## Evolution Loop
    # Input Agent State, Environmnet State, Event Queue
    # Output: Logs
    
    ## Results Readout
    # Input: Logs
    # Output: ???    
    



if __name__ == "__main__":
    main()