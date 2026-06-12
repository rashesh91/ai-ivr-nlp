#!/usr/bin/env python3
"""
NLP detection accuracy test.

Runs all sample calls through the live NLP service and prints a report:
  - Per-call result (expected vs detected)
  - Overall language detection accuracy
  - Overall intent detection accuracy
  - Average confidence score

Usage:
    python3 simulator/run_demo.py [--url http://localhost:8080]
"""
import argparse
import sys
import time
import requests
from sample_calls import SAMPLE_CALLS

GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"


def detect(text: str, call_id: str, base_url: str) -> dict:
    resp = requests.post(
        f"{base_url}/detect/text",
        json={"text": text, "call_id": call_id},
        timeout=45,
    )
    resp.raise_for_status()
    return resp.json()


def run(base_url: str):
    print(f"\n{BOLD}{CYAN}AI IVR NLP — Detection Accuracy Test{RESET}")
    print(f"Service: {base_url}")
    print("─" * 72)

    # Check health first
    try:
        h = requests.get(f"{base_url}/health", timeout=5).json()
        ollama = f"{GREEN}✓{RESET}" if h.get("ollama") else f"{RED}✗{RESET}"
        whisper = f"{GREEN}✓{RESET}" if h.get("whisper") else f"{YELLOW}─{RESET}"
        print(f"Ollama: {ollama}   Whisper: {whisper}   Model: {h.get('model','?')}\n")
    except Exception as e:
        print(f"{RED}Health check failed: {e}{RESET}")
        sys.exit(1)

    lang_correct = intent_correct = total = 0
    conf_sum = 0.0
    results = []

    for call in SAMPLE_CALLS:
        t0 = time.time()
        try:
            r = detect(call["text"], call["id"], base_url)
            elapsed = time.time() - t0

            l_ok = r["language"] == call["expected_language"]
            i_ok = r["intent"]   == call["expected_intent"]
            lang_correct  += int(l_ok)
            intent_correct += int(i_ok)
            conf_sum += r["confidence"]
            total += 1

            l_sym = f"{GREEN}✓{RESET}" if l_ok else f"{RED}✗{RESET}"
            i_sym = f"{GREEN}✓{RESET}" if i_ok else f"{RED}✗{RESET}"
            conf_bar = _bar(r["confidence"])

            print(
                f"{call['id']:<22} "
                f"lang {l_sym} {r['language']:<10} "
                f"intent {i_sym} {r['intent']:<18} "
                f"conf {conf_bar} {r['confidence']:.2f}  "
                f"({elapsed:.1f}s)"
            )
            if not l_ok or not i_ok:
                print(f"  {YELLOW}expected: lang={call['expected_language']} intent={call['expected_intent']}{RESET}")
                print(f"  reason: {r.get('reason','')}")

            results.append(r)

        except Exception as e:
            print(f"{call['id']:<22} {RED}ERROR: {e}{RESET}")
            total += 1

    # Summary
    print("\n" + "─" * 72)
    lang_acc   = lang_correct / total * 100  if total else 0
    intent_acc = intent_correct / total * 100 if total else 0
    avg_conf   = conf_sum / total if total else 0

    lang_col   = GREEN if lang_acc >= 90 else (YELLOW if lang_acc >= 75 else RED)
    intent_col = GREEN if intent_acc >= 85 else (YELLOW if intent_acc >= 70 else RED)

    print(f"{BOLD}Results ({total} calls):{RESET}")
    print(f"  Language accuracy : {lang_col}{lang_acc:5.1f}%{RESET}  ({lang_correct}/{total})")
    print(f"  Intent  accuracy  : {intent_col}{intent_acc:5.1f}%{RESET}  ({intent_correct}/{total})")
    print(f"  Avg confidence    : {avg_conf:.3f}")
    print()


def _bar(conf: float) -> str:
    filled = int(conf * 10)
    bar = "█" * filled + "░" * (10 - filled)
    if conf >= 0.8:
        color = GREEN
    elif conf >= 0.6:
        color = YELLOW
    else:
        color = RED
    return f"{color}[{bar}]{RESET}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8080")
    args = parser.parse_args()
    run(args.url)
