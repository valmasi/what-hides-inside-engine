"""Claude API calls for the daily trend pipeline (owner 2026-12-15: daily trend Short, posted on its own).

One helper, `ask()`: a single request with optional web search / web fetch, a JSON-schema answer, pause_turn handling
and a per-run spending cap. Spend is estimated from the usage block and checked before every call.
The key comes from the ANTHROPIC_API_KEY secret of the engine repo; nothing is printed except short progress lines.
"""
from __future__ import annotations

import json
import os
import re

import anthropic

# Owner 2026-12-21: "make the posts much cheaper". Sonnet writes, checks and reviews; Haiku does the simple sorting jobs.
MODEL = os.environ.get("TREND_MODEL", "claude-sonnet-5-5")
SMALL = os.environ.get("TREND_SMALL_MODEL", "claude-haiku-5-5")
# USD per million tokens (input, output, cache read), list prices Nov 2026; used only to enforce the cap.
PRICES = {"claude-opus-5-5": (4, 20, 0.2), "claude-sonnet-5-5": (2, 10, 0.1), "claude-haiku-5-5": (0.1, 0.5, 0.01)}
P_SEARCH = 0.01
CAP_USD = float(os.environ.get("TREND_RUN_CAP_USD", "2.0"))  # owner 2026-12-23: raised from 1.5; a run may lower it (day cap) or add the finishing grace

_spent = {"usd": 0.0, "calls": 0, "searches": 0}
_client: anthropic.Anthropic | None = None


class BudgetExceeded(RuntimeError):
    pass


class Refused(RuntimeError):
    pass


class BadAnswer(ValueError):
    """The model answered, but not with usable JSON. `text` = what it wrote ('' = nothing worth mending)."""

    def __init__(self, why: str, text: str = ""):
        super().__init__(why)
        self.text = text


def spent() -> dict:
    return dict(_spent, usd=round(_spent["usd"], 3))


def _cli() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(max_retries=4, timeout=900.0)
    return _client


def set_cap(usd: float) -> None:
    global CAP_USD
    CAP_USD = usd


def left() -> float:
    return CAP_USD - _spent["usd"]


def _account(usage, model: str = "") -> None:
    if usage is None:
        return
    p_in, p_out, p_cache = (p / 1e6 for p in PRICES.get(model, PRICES["claude-opus-5-5"]))  # unknown model: assume dear
    n_in, n_read, n_write = ((getattr(usage, k, 0) or 0) for k in
                             ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    if "haiku" in model and n_in + n_read + n_write > 100_000:  # Haiku 5.5 costs 5x beyond 100K prompt tokens
        p_in, p_out, p_cache = p_in * 5, p_out * 5, p_cache * 5
    cost = n_in * p_in + (getattr(usage, "output_tokens", 0) or 0) * p_out + n_read * p_cache + n_write * p_in * 1.25
    stu = getattr(usage, "server_tool_use", None)
    n = (getattr(stu, "web_search_requests", 0) or 0) if stu else 0
    cost += n * P_SEARCH
    _spent["usd"] += cost
    _spent["searches"] += n


def _json_from(content) -> dict:
    texts = [b.text for b in content if getattr(b, "type", "") == "text" and b.text.strip()]
    why, broken = ("no {...} in the text" if texts else "no text"), ""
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
                why, broken = f"invalid JSON, {e}", broken or s[i:j + 1]
                continue
    raise BadAnswer(f"model answer had no JSON object ({why})", broken)


# fields that may be empty: a model that leaves one out means "none", which is no reason to pay for a new answer
_EMPTY = {"models": [], "labels": [], "arrows": [], "red": [], "colour": "", "to": "", "word": "", "limitations": "", "date": ""}


def _mismatch(x, schema: dict, at: str = "answer") -> str:
    """First place where x does not fit the schema ('' = fits). The API cannot enforce our largest schema, so we do."""
    if "enum" in schema and x not in schema["enum"]:
        return f"{at}: {str(x)[:40]!r} is not allowed"
    kind = schema.get("type")
    num = isinstance(x, (int, float)) and not isinstance(x, bool)
    if not {"object": isinstance(x, dict), "array": isinstance(x, list), "string": isinstance(x, str), "number": num,
            "integer": num and float(x).is_integer(), "boolean": isinstance(x, bool)}.get(kind, True):
        return f"{at}: not of type {kind}"
    if kind == "object":
        for k in schema.get("required", []):
            if k not in x and k in _EMPTY:
                x[k] = type(_EMPTY[k])()
            if k not in x:
                return f"{at}.{k}: missing"
        return next((m for k, s in schema.get("properties", {}).items() if k in x and (m := _mismatch(x[k], s, f"{at}.{k}"))), "")
    if kind == "array":
        return next((m for i, v in enumerate(x) if (m := _mismatch(v, schema.get("items", {}), f"{at}[{i}]"))), "")
    return ""


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]{2,}", re.sub(r"\\[nrt]", " ", text.lower()))


def _mend(text: str, why: str, label: str) -> dict:
    """The small model repairs the punctuation of a broken answer (well under a cent, against $0.10-0.30 to write it
    again). It may not add or lose words: a mend that changes the content is refused."""
    kw = dict(model=SMALL, max_tokens=32000, output_config={"effort": "low"},
              system=("You repair broken JSON. Return the same JSON object with only its syntax corrected (missing commas, "
                      "unescaped quotes, stray brackets). Copy every key and every value exactly. Output the JSON only."),
              messages=[{"role": "user", "content": f"Parser error: {why}\n\n{text}"}])
    with _cli().messages.stream(**kw) as st:
        msg = st.get_final_message()
    _spent["calls"] += 1
    _account(msg.usage, SMALL)
    if msg.stop_reason != "end_turn":
        raise BadAnswer(f"{label}: the mend stopped early ({msg.stop_reason})")
    out = _json_from(msg.content)
    if _words(text) != _words(json.dumps(out, ensure_ascii=False)):
        raise BadAnswer(f"{label}: the mend changed the content")
    return out


def _read(content, schema: dict, label: str) -> dict:
    """The answer as checked JSON; broken punctuation is mended first."""
    try:
        out = _json_from(content)
    except BadAnswer as e:
        if not e.text:
            raise
        print(f"  {label}: broken JSON, mending it", flush=True)
        out = _mend(e.text, str(e), label)
    bad = _mismatch(out, schema)
    if bad:
        raise BadAnswer(f"{label}: {bad}")
    return out


# Per kind of request, so one refused option (e.g. in the script call) no longer loosens every later review's JSON.
_mode: dict[str, int] = {}  # 0: beta + server-side fallbacks + JSON schema, 1: plain + JSON schema, 2: plain, schema in the prompt


def _send(kw: dict, schema: dict, label: str = ""):
    key = kw["model"] + "|" + label
    while True:
        tier = _mode.get(key, 1 if "haiku" in kw["model"] else 0)  # Haiku has no server-side fallbacks
        try:
            if tier == 0:
                with _cli().beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kw) as st:
                    return st.get_final_message()
            if tier == 1:
                with _cli().messages.stream(**kw) as st:
                    return st.get_final_message()
            k2 = dict(kw)
            k2["output_config"] = {"effort": kw["output_config"]["effort"]}
            k2["system"] = kw["system"] + "\n\nAnswer with one JSON object only, matching this JSON schema:\n" + json.dumps(schema)
            with _cli().messages.stream(**k2) as st:
                return st.get_final_message()
        except (TypeError, anthropic.BadRequestError) as e:
            if tier >= 2:
                raise
            print(f"  request option not accepted ({type(e).__name__}: {str(e)[:300]}); using a simpler request", flush=True)
            _mode[key] = tier + 1


def ask(system: str, prompt: str | list, schema: dict, **kw) -> dict:
    """One structured request (options: see _ask). An answer that cannot be read or mended is asked for once more."""
    try:
        return _ask(system, prompt, schema, **kw)
    except BadAnswer as e:
        print(f"  {kw.get('label', '')}: unusable answer ({str(e)[:200]}); asking once more", flush=True)
        return _ask(system, prompt, schema, **kw)


def _ask(system: str, prompt: str | list, schema: dict, *, search: int = 0, fetch: int = 0, effort: str = "medium",
         max_tokens: int = 32000, label: str = "", model: str = "") -> dict:
    """`search`/`fetch` = max uses of the server-side web tools (0 = tool off)."""
    if _spent["usd"] >= CAP_USD:
        raise BudgetExceeded(f"run cap ${CAP_USD:.2f} reached before {label}")
    tools = []
    if search:
        tools.append({"type": "web_search_20260318", "name": "web_search", "max_uses": search})
    if fetch:
        tools.append({"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": fetch,
                      "max_content_tokens": 8000})  # a long page is cut: whole pages were most of the bill
    messages = [{"role": "user", "content": prompt}]
    model = model or MODEL
    kw = dict(model=model, max_tokens=max_tokens, system=system, messages=messages,
              output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}})
    if tools:
        kw["tools"] = tools
    for _ in range(6):  # pause_turn continuations
        msg = _send(kw, schema, label)
        _spent["calls"] += 1
        _account(msg.usage, model)
        if msg.stop_reason == "refusal":
            cat = getattr(getattr(msg, "stop_details", None), "category", None)
            raise Refused(f"{label}: model declined ({cat})")
        if msg.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": msg.content})
            continue
        if msg.stop_reason == "max_tokens":
            raise ValueError(f"{label}: answer cut off at max_tokens")
        out = _read(msg.content, schema, label)
        print(f"  {label}: ok (run spend ≈ ${_spent['usd']:.2f})", flush=True)
        return out
    raise RuntimeError(f"{label}: too many pause_turn continuations")
