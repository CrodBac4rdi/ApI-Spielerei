import os
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
  base_url = "https://integrate.api.nvidia.com/v1",
  api_key = os.environ["NVIDIA_API_KEY"]
)


nachrichten = [{"role": "user", "content": "hier kommtder prompt rein."}]



completion = client.chat.completions.create(
  model="nvidia/nemotron-3.5-lightning-30b-a3b",
  messages= nachrichten,
  temperature=1,
  top_p=0.95,
  max_tokens=16384,
  extra_body={"chat_template_kwargs":{"enable_thinking":True},"reasoning_budget":16384},
  stream=True,
  stream_options={"include_usage": True}
)

reasoning_complete = ""
answer_complete = ""
usage= None

print("---Denken---")


for chunk in completion:
  if not chunk.choices:
    usage = chunk.usage.total_tokens
    continue
  reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
  if reasoning:
    reasoning_complete += reasoning
    print(reasoning, end="")
  if chunk.choices[0].delta.content is not None:
    answer_complete += chunk.choices[0].delta.content
    # print(chunk.choices[0].delta.content, end="")


print(f"""

---Antwort---

{answer_complete},
{usage}
""")

# print(completion.model_dump_json(indent=2))


# print(f"""
# Output: {completion.choices[0].message.content}
# Model: {completion.model}
# Total Tokens: {completion.usage.total_tokens}
# Completion Tokens: {completion.usage.completion_tokens}
# Reasoning Tokens: {completion.usage.completion_tokens_details.reasoning_tokens}
# Reasoning: {completion.choices[0].message.reasoning_content}
# """)