import os
import time
import json
from dotenv import load_dotenv
from openai import OpenAI
from logger import CallLogger

load_dotenv()


class LLM:
    def __init__(self, model, denken=True):
        self.model = model
        self.denken = denken
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.environ["NVIDIA_API_KEY"],
        )
        self.logger = CallLogger()

    def chat(self, nachrichten):
        start = time.time()
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=nachrichten,
            extra_body={"chat_template_kwargs": {"enable_thinking": self.denken}},
            stream=True,
            stream_options={"include_usage": True},
        )
        antwort, reasoning, usage = self._stream_ausgeben(completion)
        self._tokens_ausgeben(usage)
        self.logger.log({
            "model": self.model,
            "input": nachrichten[-1]["content"],
            "reasoning": reasoning,
            "output": antwort,
            "dauer_s": round(time.time() - start, 2),
            "tokens": usage.model_dump() if usage else None,
        })
        return antwort

    def _stream_ausgeben(self, completion):
        antwort = ""
        reasoning_gesamt = ""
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
                reasoning_gesamt += reasoning
                print(reasoning, end="", flush=True)
            teil = chunk.choices[0].delta.content
            if teil:
                if denkt:
                    print("\n\nKI: ", end="")
                    denkt = False
                antwort += teil
                print(teil, end="", flush=True)
        return antwort, reasoning_gesamt, usage

    def _tokens_ausgeben(self, usage):
        if usage:
            print(f"\n[Tokens: rein {usage.prompt_tokens} | raus {usage.completion_tokens}"
                  f" | davon Denken {usage.completion_tokens_details.reasoning_tokens}]")

    def chat_mit_tools(self, nachrichten, tools, funktionen):
        while True:
            antwort = self.client.chat.completions.create(
            model=self.model,
            messages=nachrichten,
            tools=tools,
            extra_body={"chat_template_kwargs": {"enable_thinking": self.denken}},
            )
            msg = antwort.choices[0].message

            if not msg.tool_calls:
                return msg.content

            nachrichten.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [call.model_dump() for call in msg.tool_calls],
            })

            for call in msg.tool_calls:
                name = call.function.name
                args = json.loads(call.function.arguments)
                print(f"[Tool] {name}({args})")
                ergebnis = funktionen[name](**args)
                nachrichten.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": str(ergebnis),
                })