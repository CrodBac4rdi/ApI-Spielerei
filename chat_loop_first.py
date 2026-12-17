import os
import json
from dotenv import load_dotenv
from openai import OpenAI
import time
from logger import CallLogger

load_dotenv()

client = OpenAI(
  base_url="https://integrate.api.nvidia.com/v1",
  api_key=os.environ["NVIDIA_API_KEY"]
)

MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"

nachrichten = [{"role": "system", "content": "Du antwortest kurz auf Deutsch."}]

logger = CallLogger()

while True:
  eingabe = input("\nDu: ")
  if eingabe == "exit":
    break
  if eingabe == "/verlauf":
    print(json.dumps(nachrichten, indent=2, ensure_ascii=False))
    continue

  nachrichten.append({"role": "user", "content": eingabe})

  start = time.time()
  completion = client.chat.completions.create(
    model=MODEL,
    messages=nachrichten,
    extra_body={"chat_template_kwargs": {"enable_thinking": True}},
    stream=True,
    stream_options={"include_usage": True},
  )

  answer_complete = ""
  reasoning_complete = ""
  usage = None
  denkt = False
  for chunk in completion:
    if not chunk.choices:
      usage = chunk.usage
      continue
    reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
    if reasoning:
      if not denkt:
        print("\n[Denken]")
        denkt = True
      reasoning_complete += reasoning
      print(reasoning, end="", flush=True)
    teil = chunk.choices[0].delta.content
    if teil:
      if denkt:
        print("\n\nKI: ", end="")
        denkt = False
      answer_complete += teil
      print(teil, end="", flush=True)

  nachrichten.append({"role": "assistant", "content": answer_complete})

  if usage:
    print(f"\n[Tokens: rein {usage.prompt_tokens} | raus {usage.completion_tokens}"
          f" | davon Denken {usage.completion_tokens_details.reasoning_tokens}]")

  logger.log({
    "model": MODEL,
    "input": eingabe,
    "reasoning": reasoning_complete,
    "output": answer_complete,
    "dauer_s": round(time.time() - start, 2),
    "tokens": usage.model_dump() if usage else None,
  })