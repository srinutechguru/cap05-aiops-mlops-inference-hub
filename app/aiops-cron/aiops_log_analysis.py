import json
import os
import re
import requests
import numpy as np
from sklearn.ensemble import IsolationForest

APP_ENV = os.getenv("APP_ENV", "dev")
CONTAMINATION = float(os.getenv("CONTAMINATION", "0.20"))
LOG_FILE = os.getenv("LOG_FILE", "sample_logs.txt")
OLLAMA_URL = os.getenv("OLLAMA_URL", "").strip()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")


def extract_features(lines: list[str]) -> np.ndarray:
    rows = []
    for line in lines:
        m = re.search(r"latency_ms=(\d+)", line)
        latency = int(m.group(1)) if m else 0
        severity = 2 if "ERROR" in line else (1 if "WARN" in line else 0)
        rows.append([latency, severity])
    return np.array(rows)


def ask_ollama_rca(anomalies: list[str]) -> str:
    if not OLLAMA_URL or not anomalies:
        return "Ollama RCA skipped (OLLAMA_URL unset or no anomalies detected)."
    prompt = (
        "Provide a concise 2-sentence SRE root-cause summary and immediate action "
        f"for these Kubernetes log anomalies:\n" + "\n".join(anomalies)
    )
    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except Exception as exc:
        return f"Ollama unavailable (non-fatal): {exc}"


def main() -> None:
    with open(LOG_FILE, "r", encoding="utf-8") as fh:
        lines = [line.strip() for line in fh if line.strip()]

    features = extract_features(lines)
    clf = IsolationForest(contamination=CONTAMINATION, random_state=42)
    preds = clf.fit_predict(features)

    anomalies = [line for line, pred in zip(lines, preds) if pred == -1]
    report = {
        "service": "cap05-aiops-cron",
        "environment": APP_ENV,
        "contamination": CONTAMINATION,
        "total_logs": len(lines),
        "anomalies_found": len(anomalies),
        "anomalies": anomalies,
        "ollama_rca": ask_ollama_rca(anomalies),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
