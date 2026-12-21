"""Claude API calls for the daily trend pipeline (owner 2026-12-15: daily trend Short, posted on its own).

One helper, `ask()`: a single request with optional web search / web fetch, a JSON-schema answer, pause_turn handling
and a per-run spending cap. Spend is estimated from the usage block and checked before every call.
The key comes from the ANTHROPIC_API_KEY secret of the engine repo; nothing is printed except short progress lines.
"""
from __future__ import annotations

import json
import os

import anthropic

MODEL = os.environ.get("TREND_MODEL", "claude-opus-5-5")
# USD per token (Claude Opus 5.5 list prices) and per web search; used only to enforce the cap.
P_IN, P_OUT, P_CACHE, P_SEARCH = 4 / 1e6, 20 / 1e6, 0.4 / 1e6, 0.01
CAP_USD = float(os.environ.get("TREND_RUN_CAP_USD", "7"))  # 2026-12-19: + ~$1-2 per mechanism cutaway

_spent = {"usd": 0.0, "calls": 0, "searches": 0}
_client: anthropic.Anthropic | None = None


class BudgetExceeded(RuntimeError):
    pass


class Refused(RuntimeError):
    pass


def spent() -> dict:
    return dict(_spent, usd=round(_spent["usd"], 3))


def _cli() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(max_retries=4, timeout=900.0)
    return _client


def _account(usage) -> None:
    if usage is None:
        return
    cost = (getattr(usage, "input_tokens", 0) or 0) * P_IN + (getattr(usage, "output_tokens", 0) or 0) * P_OUT
    cost += (getattr(usage, "cache_read_input_tokens", 0) or 0) * P_CACHE
    cost += (getattr(usage, "cache_creation_input_tokens", 0) or 0) * P_IN * 1.25
    stu = getattr(usage, "server_tool_use", None)
    n = (getattr(stu, "web_search_requests", 0) or 0) if stu else 0
    cost += n * P_SEARCH
    _spent["usd"] += cost
    _spent["searches"] += n


def _json_from(content) -> dict:
    texts = [b.text for b in content if getattr(b, "type", "") == "text" and b.text.strip()]
    why = "no {...} in the text" if texts else "no text"
    for t in reversed(texts):
        s = t.strip()
        if s.startswith("```"):
            s = s.strip("`")
            s = s[s.find("{"):]
        i, j = s.find("{"), s.rfind("}")
        if i >= 0 and j > i:
            try:
                return json.loads(s[i:j + 1])
            except json.JSONDecodeError as e:
                why = f"invalid JSON, {e}"
                continue
    raise ValueError(f"model answer had no JSON object ({why})")


_mode = {"tier": 0}  # 0: beta + server-side fallbacks + JSON schema, 1: plain + JSON schema, 2: plain, schema in the prompt


def _send(kw: dict, schema: dict):
    while True:
        try:
            if _mode["tier"] == 0:
                with _cli().beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kw) as st:
                    return st.get_final_message()
            if _mode["tier"] == 1:
                with _cli().messages.stream(**kw) as st:
                    return st.get_final_message()
            k2 = dict(kw)
            k2["output_config"] = {"effort": kw["output_config"]["effort"]}
            k2["system"] = kw["system"] + "\n\nAnswer with one JSON object only, matching this JSON schema:\n" + json.dumps(schema)
            with _cli().messages.stream(**k2) as st:
                return st.get_final_message()
        except (TypeError, anthropic.BadRequestError) as e:
            if _mode["tier"] >= 2:
                raise
            print(f"  request option not accepted ({type(e).__name__}: {str(e)[:300]}); using a simpler request", flush=True)
            _mode["tier"] += 1


def ask(system: str, prompt: str | list, schema: dict, *, search: int = 0, fetch: int = 0, effort: str = "medium",
        max_tokens: int = 32000, label: str = "") -> dict:
    """One structured request. `search`/`fetch` = max uses of the server-side web tools (0 = tool off)."""
    if _spent["usd"] >= CAP_USD:
        raise BudgetExceeded(f"run cap ${CAP_USD:.2f} reached before {label}")
    tools = []
    if search:
        tools.append({"type": "web_search_20260318", "name": "web_search", "max_uses": search})
    if fetch:
        tools.append({"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": fetch})
    messages = [{"role": "user", "content": prompt}]
    kw = dict(model=MODEL, max_tokens=max_tokens, system=system, messages=messages,
              output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}})
    if tools:
        kw["tools"] = tools
    for _ in range(6):  # pause_turn continuations
        msg = _send(kw, schema)
        _spent["calls"] += 1
        _account(msg.usage)
        if msg.stop_reason == "refusal":
            cat = getattr(getattr(msg, "stop_details", None), "category", None)
            raise Refused(f"{label}: model declined ({cat})")
        if msg.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": msg.content})
            continue
        if msg.stop_reason == "max_tokens":
            raise ValueError(f"{label}: answer cut off at max_tokens")
        out = _json_from(msg.content)
        print(f"  {label}: ok (run spend ≈ ${_spent['usd']:.2f})", flush=True)
        return out
    raise RuntimeError(f"{label}: too many pause_turn continuations")
