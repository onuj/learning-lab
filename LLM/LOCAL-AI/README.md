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
`"finish_reason": "stop"`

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
3. assitant: the model's replies and sent back so it "remembers"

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

### Quantization

Quantization damage shows on harder tasks. On the easy prompt, Q2_K model was fine. Once it had to count and compare, Q4_K_M was slightly off and Q2_K was badly off. Wrong values aren't only a quantization problem. Any model can produce wrong values and three things just raise or lower the odss:

1. Model size
2. Quantization
3. Task difficulty

Here is the API call I used to test the accuracy and speed using quantization:
```bash
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {
        "role": "system",
        "content": "You read SSH logs. Reply with JSON with the keys user and count: the user with the most failed logins, and how many."
      },
      {
        "role": "user",
        "content": "Failed password for admin from 203.0.113.9\nAccepted password for bob from 203.0.113.4\nFailed password for root from 203.0.113.9\nFailed password for admin from 203.0.113.7\nFailed password for root from 203.0.113.9\nAccepted password for admin from 203.0.113.2\nFailed password for admin from 203.0.113.9"
      }
    ],
    "temperature": 0,
    "max_tokens": 100,
    "response_format": {"type": "json_object"}
  }'
```

Answered by model:

- `Q2_K	bob, 1	42 tok/s`
- `Q4_K_M	admin, 4	33 tok/s`
- `Q8_0	admin, 4	21 tok/s`

Correct answer: `admin, 3`

So in this case, it shows that Q4_K_M was the best pick as it got the same result as the "better quality" Q8_0, but with faster speed.

### Slots (Parallel)

Slots is another way of saying parallel. So basically being able to multi-task. To add this functionality, use the `-np` option with the number of desired parallel slots.

The trade-off is that without raising the `-c` value (context), the total context per slot is smaller (in this case 4096 / 2), meaning each slot only gets 2048 context limit.