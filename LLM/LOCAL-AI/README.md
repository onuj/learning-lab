# Notes

## New Concepts

Today, learned about ways to interact with local AI models, specifically, the `qwen3.6` one serving on my server. 

### Max tokens

Created an `ask.json` file, but setting a max token to `300`:
```json
{
  "model": "qwen3.6",
  "messages": [
    {"role": "user", "content": "In one sentence, what is an API?"}
  ],
  "max_tokens": 300
}
```
When interacting with the API, the finished reason of the model's response was due to the length:  
`"finish_reason": "length"`

Once I set the token ceiling higher, it was able to finish the reasoning and stop due to completion:  
`"finish_reason": "length"`

Users can remove the reasoning, but only in models that support it. By adding the `"chat_template_kwargs": {"enable_thinking": false},` option, the reponse was much quicker and used way less tokens.

### Temperature

Temperature controls the behavior of choosing the next word. If the temperature is set to `0`, then it **always** takes the most likely word. The higher it gets, the crazier it gets :P

To test this, I set the temperature in the JSON to `1.5` and got inconsistent outputs:
```json
"content": "An API (Application Programming Interface) is a set of protocols and tools that allows different software applications to communicate and interact with each other."

"content": "An API (Application Programming Interface) is a set of defined rules and protocols that allows different software applications to communicate and interact with each other."

"content": "An API (Application Programming Interface) is a set of rules and protocols that allows different software applications to communicate and exchange data with each other."
```

But when I set the temperature to `0`, got a more consistent response:
```json
"content": "An API (Application Programming Interface) is a set of defined rules that enables different software applications to communicate and exchange data with each other."

"content": "An API (Application Programming Interface) is a set of defined rules that enables different software applications to communicate and exchange data with each other."

"content": "An API (Application Programming Interface) is a set of defined rules that enables different software applications to communicate and exchange data with each other."
```

### Instructions/additional roles

There are more than one role for the model:

1. system: informs model what to do, format, refuse, etc.
2. user: the human that asks the question or provides data
3. assitant: the model's replies and sent back so it remembers (RAG)

Example of adding a system role:
```json
{
  "model": "qwen3.6",
  "messages": [
    {"role": "system", "content": "You extract events from school emails. Reply with JSON only, in this shape: {\"event\": string, \"date\": \"YYYY-MM-DD\", \"time\": string or null}. Today is 2026-12-17."},
    {"role": "user", "content": "Hi parents! Quick reminder that the winter concert is next Tuesday at 6:30pm in the gym. Please arrive 15 minutes early."}
  ],
  "max_tokens": 2000,
  "temperature": 0,
  "chat_template_kwargs": {"enable_thinking": false}
}
```

This is the structure my family hub uses when trying to extract emails.
Talking about structure...

### Structured responses!

So one thing to note: when coding in Python and getting responses back from the model, the content can have a mix of string and json and that will confuse the code. So to mitigate this, the json request needs to have a `"response_format": {"type": "json_object"}` so that Python will be able to handle the response type.