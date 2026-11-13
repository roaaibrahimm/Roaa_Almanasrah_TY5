"""Read enforced container limits and kernel peak counters after a local benchmark."""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def docker(*args: str) -> str:
    return subprocess.check_output(["docker",*args],text=True,encoding="utf-8").strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project",default="ty5-cpu8")
    parser.add_argument("--out",required=True)
    args = parser.parse_args()
    names = docker("ps","--filter",f"label=com.docker.compose.project={args.project}",
                   "--format","{{.Names}}").splitlines()
    report = {"kind":"container memory envelope, not a physical8 GB machine",
              "at_utc":datetime.now(timezone.utc).isoformat(),"project":args.project,"containers":[]}
    for name in names:
        info = json.loads(docker("inspect",name))[0]
        service = info["Config"]["Labels"]["com.docker.compose.service"]
        counters = {}
        for field in ("memory.current","memory.peak","memory.max","memory.swap.current","memory.events"):
            counters[field] = docker("exec",name,"cat","/sys/fs/cgroup/"+field)
        events = {key:int(value) for key,value in (line.split() for line in counters["memory.events"].splitlines())}
        report["containers"].append({
            "name":name,"service":service,"image":info["Config"]["Image"],
            "image_id":info["Image"],"limit_bytes":info["HostConfig"]["Memory"],
            "cgroup_limit_bytes":int(counters["memory.max"]),"nano_cpus":info["HostConfig"]["NanoCpus"],
            "memory_swap_limit_bytes":info["HostConfig"]["MemorySwap"],
            "peak_bytes":int(counters["memory.peak"]),"current_bytes":int(counters["memory.current"]),
            "swap_current_bytes":int(counters["memory.swap.current"]),"memory_events":events,
            "oom_killed":info["State"]["OOMKilled"],"restart_count":info["RestartCount"],
            "gpu_device_requests":info["HostConfig"].get("DeviceRequests") or []})
    containers = report["containers"]
    report["total_limit_bytes"] = sum(c["limit_bytes"] for c in containers)
    # Sum of individual lifetime peaks is a conservative bound, not a concurrent sample.
    report["sum_of_individual_peaks_bytes"] = sum(c["peak_bytes"] for c in containers)
    report["checks"] = {
        "all_three_services": {c["service"] for c in containers} == {"app","qdrant","ollama"},
        "limits_at_most_5_5_gib": 0 < report["total_limit_bytes"] <= 5.5*1024**3,
        "all_limits_enforced": all(0<c["peak_bytes"]<=c["limit_bytes"]==c["cgroup_limit_bytes"] for c in containers),
        "no_oom": all(not c["oom_killed"] and c["memory_events"].get("oom",0)==0
                      and c["memory_events"].get("oom_kill",0)==0 for c in containers),
        "no_swap": all(c["swap_current_bytes"]==0 and c["memory_swap_limit_bytes"]==c["limit_bytes"] for c in containers),
        "no_restarts": all(c["restart_count"]==0 for c in containers),
        "no_gpu_devices": all(not c["gpu_device_requests"] for c in containers),
    }
    if any(c["service"]=="app" for c in containers):
        app = next(c["name"] for c in containers if c["service"]=="app")
        report["ollama_runtime"] = json.loads(docker("exec",app,"python","-c",
            "import json,requests;print(json.dumps({p:requests.get('http://ollama:11434'+p).json() for p in ['/api/version','/api/ps']}))"))
    output = Path(args.out)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({"checks":report["checks"],"sum_of_individual_peaks_bytes":report["sum_of_individual_peaks_bytes"]}))
    if not all(report["checks"].values()):
        raise SystemExit(1)


if __name__=="__main__":
    main()
