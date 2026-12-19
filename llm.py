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
            timeout=120,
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
        antwort, reasoning, usage, _ = self._stream_ausgeben(completion)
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
 
    def chat_mit_tools(self, nachrichten, tools, funktionen):
        while True:
            print(f"\n[{self.model} denkt ...]")
            start = time.time()
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=nachrichten,
                tools=tools,
                extra_body={"chat_template_kwargs": {"enable_thinking": self.denken}},
                stream=True,
                stream_options={"include_usage": True},
            )
            antwort, reasoning, usage, tool_calls = self._stream_ausgeben(completion)
            self._tokens_ausgeben(usage)
            self.logger.log({
                "model": self.model,
                "input": nachrichten[-1]["content"],
                "reasoning": reasoning,
                "output": antwort,
                "tool_calls": tool_calls,
                "dauer_s": round(time.time() - start, 2),
                "tokens": usage.model_dump() if usage else None,
            })
 
            if not tool_calls:
                return antwort
 
            nachrichten.append({
                "role": "assistant",
                "content": antwort,
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {"name": tc["name"], "arguments": tc["arguments"]},
                    }
                    for tc in tool_calls
                ],
            })
 
            for tc in tool_calls:
                args = json.loads(tc["arguments"] or "{}")
                print(f"\n[Tool] {tc['name']}({args})")
                ergebnis = funktionen[tc["name"]](**args)
                nachrichten.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": str(ergebnis),
                })
 
    def frage(self, text):
        antwort = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": text}],
            extra_body={"chat_template_kwargs": {"enable_thinking": self.denken}},
        )
        return antwort.choices[0].message.content
 
    def _stream_ausgeben(self, completion):
        antwort = ""
        reasoning_gesamt = ""
        usage = None
        denkt = False
        tool_calls = {}
        for chunk in completion:
            if not chunk.choices:
                usage = chunk.usage
                continue
            delta = chunk.choices[0].delta
 
            reasoning = getattr(delta, "reasoning_content", None)
            if reasoning:
                if not denkt:
                    print("\n[Denken]")
                    denkt = True
                reasoning_gesamt += reasoning
                print(reasoning, end="", flush=True)
 
            if delta.content:
                if denkt:
                    print("\n\nKI: ", end="")
                    denkt = False
                antwort += delta.content
                print(delta.content, end="", flush=True)
 
            if delta.tool_calls:
                for tc in delta.tool_calls:
                    eintrag = tool_calls.setdefault(tc.index, {"id": "", "name": "", "arguments": ""})
                    if tc.id:
                        eintrag["id"] = tc.id
                    if tc.function and tc.function.name:
                        eintrag["name"] += tc.function.name
                    if tc.function and tc.function.arguments:
                        eintrag["arguments"] += tc.function.arguments
 
        return antwort, reasoning_gesamt, usage, list(tool_calls.values())
 
    def _tokens_ausgeben(self, usage):
        if usage:
            print(f"\n[Tokens: rein {usage.prompt_tokens} | raus {usage.completion_tokens}"
                  f" | davon Denken {usage.completion_tokens_details.reasoning_tokens}]")
 