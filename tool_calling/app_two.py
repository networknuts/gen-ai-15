import os
import requests
from dotenv import load_dotenv
from openai import OpenAI 
import json 

# STEP 1: SETUP THE ENVIRONMENT
load_dotenv()
client = OpenAI()
f = open("weather_tool_description.txt")
weather_tool_description = f.read()
f.close()

f = open("order_tool_description.txt")
order_tool_description = f.read()
f.close()

# STEP 2: CREATE THE TOOLS
def get_weather(zipcode):
    country_code = "in"
    openweathermap_api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    url = f"https://api.openweathermap.org/data/2.5/weather?zip={zipcode},{country_code}&appid={openweathermap_api_key}"
    response = requests.get(url)
    result = response.json()
    return result 

def get_order(user):
    url = f"http://localhost:8081/delivery/{user}"
    response = requests.get(url)
    result = response.json()
    return result

# STEP 3: CREATE THE TOOL SCHEMA / BLUEPRINT
openai_tools = [
    {
        "type": "function",
        "name": "get_weather",
        "strict": False,
        "description": weather_tool_description,
        "parameters": {
            "type": "object",
            "properties": {
                "zipcode": {
                    "type": "string",
                    "description": "The zipcode of the location to get the weather of."
                },
            },
            "required": ["zipcode"],
            "additionalProperties": False
        },
    },
    {
        "type": "function",
        "name": "get_order",
        "strict": False,
        "description": order_tool_description,
        "parameters": {
            "type": "object",
            "properties": {
                "user": {
                    "type": "string",
                    "description": "The ID of the user to fetch order information of."
                },
            },
            "required": ["user"],
            "additionalProperties": False
        },
    },
]

# STEP 4: ASK CUSTOMER FOR QUERY
human_query = input("Enter prompt: ")

# STEP 5: MAKE THE FIRST LLM CALL
response = client.responses.create(
    model="gpt-6.1-sol",
    tools=openai_tools,
    input=human_query
)

# STEP 6: RUN TOOL
tool_output = []

for item in response.output:
    if item.type == "function_call":
        arguments = json.loads(item.arguments)
        if item.name == "get_weather":
            result = get_weather(arguments['zipcode'])
            print("RAW FUNCTION OUTPUT")
            print(result)
            print("="*50)
        elif item.name == "get_order":
            result = get_order(arguments['user'])
            print("RAW FUNCTION OUTPUT")
            print(result)
            print("="*50)
        else:
            result = "unknown function called"

        tool_output.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps({"result": result})
        })

# STEP 7: SEND OUTPUT AND PREVIOUS MESSAGE TO LLM 
final_response = client.responses.create(
    model="gpt-6.1-sol",
    input=tool_output,
    previous_response_id=response.id
)

# STEP 8: PRINT OUTPUT
print("AI OUTPUT")
print(final_response.output_text)