#!/usr/bin/env python3
"""Local-only Ollama smoke/benchmark; no dependencies, no model downloads."""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:11434"
MODELS = ("gemma4:12b-it-q4_K_M", "gemma4:26b-a4b-it-q4_K_M",
          "gemma4:12b-it-q8_0", "gemma4:e4b-it-q4_K_M", "gemma4:e2b-it-q4_K_M",
          "gemma4:31b-it-q4_K_M")
PROMPT = ("Write a Python 3 function that reads a tab-separated table with columns sample and count, "
          "validates nonnegative integer counts, groups counts by sample, and returns a sorted dictionary. "
          "Use only the standard library. Explain two edge cases. Keep it under 300 words.")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

def api(path, payload=None, timeout=180):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with OPENER.open(req, timeout=timeout) as response:
        return json.load(response)

def rate(count, duration_ns):
    return round(count * 1e9 / duration_ns, 2) if count and duration_ns else None

def metric(response):
    return {"done": response.get("done"),
            "done_reason": response.get("done_reason"),
            "load_seconds": round(response.get("load_duration", 0) / 1e9, 3),
            "total_seconds": round(response.get("total_duration", 0) / 1e9, 3),
            "prompt_tokens": response.get("prompt_eval_count"),
            "prompt_tokens_per_second": rate(response.get("prompt_eval_count"), response.get("prompt_eval_duration")),
            "generated_tokens": response.get("eval_count"),
            "generated_tokens_per_second": rate(response.get("eval_count"), response.get("eval_duration")),
            "response_nonempty": bool(response.get("response") or response.get("message", {}).get("content"))}

def local_model_present(model):
    models = api("/api/tags").get("models", [])
    return any(model in (m.get("name"), m.get("model")) for m in models)

def model_state(model):
    for m in api("/api/ps").get("models", []):
        if model in (m.get("name"), m.get("model")):
            return {k: m.get(k) for k in ("name", "model", "size", "size_vram", "context_length", "expires_at")}
    return None

def tool_test(model, context, timeout):
    # Only a synthetic named function. The model's output is never executed as code.
    tool = {"type": "function", "function": {"name": "get_fixture_count",
            "description": "Return the synthetic count for a named sample.",
            "parameters": {"type": "object", "properties": {"sample": {"type": "string"}},
                           "required": ["sample"]}}}
    messages = [{"role": "user", "content": "Use the get_fixture_count tool for sample TEST_A. Do not guess its value."}]
    payload = {"model": model, "messages": messages, "tools": [tool], "stream": False,
               "think": False, "keep_alive": "2m", "options": {"num_ctx": context, "num_predict": 256}}
    first = api("/api/chat", payload, timeout)
    assistant = first.get("message", {})
    calls = assistant.get("tool_calls", [])
    valid = (len(calls) == 1 and calls[0].get("function", {}).get("name") == "get_fixture_count"
             and calls[0].get("function", {}).get("arguments") == {"sample": "TEST_A"})
    if not valid:
        return {"requested_expected_tool": False, "tool_call_count": len(calls)}
    messages += [assistant, {"role": "tool", "tool_name": "get_fixture_count", "content": "47"}]
    second = api("/api/chat", payload, timeout)
    answer = second.get("message", {}).get("content", "")
    return {"requested_expected_tool": True, "final_mentions_fixture_value_47": "47" in answer,
            "final_answer": answer}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODELS[0], choices=MODELS)
    parser.add_argument("--context", type=int, default=8192, choices=(4096,8192,16384,32768,64000))
    parser.add_argument("--repeat", type=int, choices=(1,2,3), default=1)
    parser.add_argument("--timeout", type=int, default=300, choices=(120,300,600))
    parser.add_argument("--tool-test", action="store_true")
    args = parser.parse_args()
    try:
        version = api("/api/version", timeout=5).get("version")
        if not local_model_present(args.model):
            raise RuntimeError("Model not installed locally; refusing to initiate generation. Use approved ollama pull.")
        show = api("/api/show", {"model": args.model})
        report = {"endpoint": BASE, "ollama_version": version, "model": args.model,
                  "requested_context": args.context, "capabilities": show.get("capabilities"),
                  "run_results": [], "notes": "Synthetic prompt, think=false; first run may include model loading. Compare same prompt/settings; does not fill the entire context."}
        for i in range(args.repeat):
            start = time.monotonic()
            response = api("/api/generate", {"model": args.model, "prompt": PROMPT, "stream": False,
                           "think": False, "keep_alive": "2m",
                           "options": {"num_ctx": args.context, "num_predict": 512}},
                           args.timeout)
            report["run_results"].append({"run": i+1, "wall_seconds": round(time.monotonic()-start,3),
                                           **metric(response), "loaded_model": model_state(args.model)})
        if args.tool_test:
            report["tool_test"] = tool_test(args.model, args.context, args.timeout)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        good = all(x["done"] and x["response_nonempty"] for x in report["run_results"])
        if args.tool_test:
            good = good and report["tool_test"]["requested_expected_tool"] and report["tool_test"].get("final_mentions_fixture_value_47")
        return 0 if good else 2
    except (OSError, ValueError, RuntimeError, urllib.error.URLError) as exc:
        print(f"LOCAL TEST FAILED: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
