import os
from openai import OpenAI
import json
import yfinance as yf

LITELLM_API_BASE = "http://localhost:4000"
#LLM_MODEL_NAME = "ollama/llama3.2" 
LLM_MODEL_NAME = "gemini-flash-latest" 
#LLM_MODEL_NAME = "openai-gpt-5-nano" 

def get_stock_price(ticker: str):
    ticker_info = yf.Ticker(ticker).info
    current_price = ticker_info.get("currentPrice")
    return {"ticker": ticker, "current_price": current_price}


def get_dividend_date(ticker: str):
    ticker_info = yf.Ticker(ticker).info
    dividend_date = ticker_info.get("dividendDate")
    return {"ticker": ticker, "dividend_date": dividend_date}


tools = [
     {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Use this function to get the current price of a stock.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "The ticker symbol for the stock, e.g. GOOG",
                    }
                },
                "required": ["ticker"],
            },
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_dividend_date",
            "description": "Use this function to get the next dividend payment date of a stock.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "The ticker symbol for the stock, e.g. GOOG",
                    }
                },
                "required": ["ticker"],
            },
        }
    },
]


available_functions = {
    "get_stock_price": get_stock_price,
    "get_dividend_date": get_dividend_date,
}



try:
    client = OpenAI(
        api_key="sk-1234", 
        base_url=LITELLM_API_BASE
    )

   

    print(f"Připojuji se k LiteLLM na {LITELLM_API_BASE} a volám model {LLM_MODEL_NAME}...")

    messages = []
    messages.append({"role": "system", "content": "You are a helpful assistant."})
    messages.append({"role": "developer", "content": "You are a helpful assistant."})
    messages.append({"role": "user", "content": "Get the current price of GOOG."})

    response = client.chat.completions.create(
        model=LLM_MODEL_NAME,
        messages=messages,
        max_tokens=300,
        tools=tools,
        tool_choice="auto"
    )

    #print("response:")
    #print(response)

    if response.choices[0].message.tool_calls is not None:
        function_call = response.choices[0].message.tool_calls[0]
        function_name = function_call.function.name
        function_args = function_call.function.arguments

        function_args_dict = json.loads(function_args)
        #print("function_args_dict:")
        #print(function_args_dict)

        function_result = available_functions[function_name](**function_args_dict)
        function_result_str = json.dumps(function_result)
        #print("function_result_str:")
        #print(function_result_str)

        messages.append({
            "role": "assistant",
            "tool_calls": [
                {
                    "id": function_call.id,  
                    "type": "function",
                    "function": {
                        "name": function_name,
                        "arguments": function_result_str,
                    }
                }
            ]
        })
        messages.append({
            "role": "tool",
            "tool_call_id": function_call.id,  
            "name": function_name,
            "content": function_result_str,
        })

        #print("messages:")
        #print(messages) 

        response2 = client.chat.completions.create(
            model=LLM_MODEL_NAME,
            messages=messages,
            max_tokens=300,
            tools=tools,
            tool_choice="auto"
        )

        #print("response2:")
        #print(response2)

        if response2.choices[0].message.content is not None:
            print("Final content:")
            print(response2.choices[0].message.content)
    
    else:
        print("Response content is None")
    
    messages.append(response.choices[0].message)
    #print("messages:")
    #print(messages) 


except Exception as e:
    print(f"Chyba: {e}")    