# Problem with LangChain and Gemini 3 Thought Signatures

## Thought Signatures
> Thought signatures are encrypted representations of the model's internal thought process. Thought signatures preserve the Gemini reasoning state during multi-turn and multi-step conversations, which can be useful when using function calling.
> https://docs.cloud.google.com/vertex-ai/generative-ai/docs/thought-signatures

This is an innovative feature of Gemini models. I am not intimately familiar with any other LLMs so I am not sure if they have similar features.

We all know the models reason and perform tasks. Sometimes, the task involves multiple tool calls. The model needs to wait for the tool results before proceeding to the next step.

Model call 1 -> Reason 1 -> Tool Call 1 -> Tool Result 1 -> Model call 2 -> Reason 2 -> Tool Call 2 -> Tool Result 2 -> Final Answer

Usually, in AI engineering, we may not put back previous `Reason`. The model can infer from the conversation history and tool results.

Thought signatures allow us to put back the previous `Reason` to the model in a way that the model can resume its reasoning from where it left off. This is totally different from just putting back the previous `Reason` as text.

Model call 1 -> Reason 1 -> Tool Call 1 -> Tool Result 1 -> Model call 2 (with thought signature) -> Continuing Reason 1 -> Tool Call 2 -> Tool Result 2 -> Final Answer

Disclaimer: I am not affiliated with Google. This is just my understanding from reading the documentation and experimenting with it. So, take it with a grain of salt.

## Gemini 3 Strict Thought Signature Requirement
Gemini 3 models require thought signatures for multi-step tool use. If you don't provide the thought signature, the model will throw an error.

## What LangChain did.
Instead of letting it throw an error, LangChain silently provides a dummy thought signature if the developers do not provide one.

https://github.com/langchain-ai/langchain-google/blob/69a92c4ffac3cec02f51865882ab7fc08f5ba2d9/libs/genai/langchain_google_genai/chat_models.py#L799

## How you can properly use Thought Signatures in LangChain
```python
ai_message = AIMessage(
    content="",
    tool_calls=[tool_call],
    additional_kwargs=response.additional_kwargs,
)
```

We can feed previous response's `additional_kwargs` to the Tool Call message.

This is thought signature demo for tool call. There are normal thought signatures for normal LLM responses generation. Guess what? It's not additional_kwargs again. You need to provide previous response's generated parts as a list.

## Recommendations
If you are using Gemini 3 models with LangChain and doing multi-step tool use, I highly recommend you to enable thought signatures properly. This will improve the model performance.

## How to Run
With Thought Signature:
```bash
python ./thought.py --thought-signature True
```
Without Thought Signature:
```bash
python ./thought.py --thought-signature False
``` 
