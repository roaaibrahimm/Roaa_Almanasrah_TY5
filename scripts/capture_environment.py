"""Capture local model/runtime metadata without customer content or secrets."""
import argparse
import json
import os
import platform
import subprocess
from pathlib import Path

import requests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ollama", default="http://localhost:11434")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    data = {"python": platform.python_version(), "platform": platform.platform(),
            "logical_cpus": os.cpu_count(), "processor": os.getenv("PROCESSOR_IDENTIFIER",platform.processor()),
            "commit": subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()}
    for key, endpoint in [("models","/api/tags"),("running_models","/api/ps"),("ollama_version","/api/version")]:
        data[key] = requests.get(args.ollama+endpoint,timeout=5).json()
    if os.name == "nt":
        import ctypes
        class Memory(ctypes.Structure):
            _fields_ = [("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(name,ctypes.c_ulonglong)
                for name in ("total_phys","avail_phys","total_page","avail_page","total_virtual","avail_virtual","extended")]
        memory = Memory()
        memory.length = ctypes.sizeof(memory)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            data["physical_memory_bytes"] = memory.total_phys
            data["available_memory_bytes_at_capture"] = memory.avail_phys
    output = Path(args.out)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("Environment captured; no documents or request bodies included.")


if __name__ == "__main__":
    main()
