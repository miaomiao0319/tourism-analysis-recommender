"""Create the downloadable preview from the actual demo HTTP responses and Vue UI."""
import argparse
import base64
import gzip
import itertools
import json
import os
import subprocess
from pathlib import Path

from backend.app import create_app
from scripts.web_sample import BATCH, ROWS, SampleRepository

ROOT = Path(__file__).resolve().parents[1]


def recordings():
    http = create_app({"ACTIVE_BATCH_ID": BATCH, "TESTING": True}, SampleRepository()).test_client()
    dataset = http.get("/api/v1/dataset").get_json()
    dictionaries = dataset["data"]["dictionaries"]
    regions = {r["key"]: r["level"] + "_key" for r in dictionaries["regions"]}
    results = {}
    for region, tag, mode in itertools.product(["", *regions], ["", *(t["code"] for t in dictionaries["types"])],
                                               ("balanced", "interest", "quality")):
        if not (region or tag):
            continue
        body = dict(batch_id=BATCH, mode=mode, type_codes=[tag] if tag else [])
        if region:
            body[regions[region]] = region
        response = http.post("/api/v1/recommendations", json=body)
        if response.status_code != 200:
            raise ValueError(response.get_json())
        results["|".join((region, tag, mode))] = response.get_json()
    details = {row["attraction_id"]: http.get("/api/v1/attractions/" + row["attraction_id"],
               query_string={"batch_id": BATCH}).get_json() for row in ROWS}
    params = dict(batch_id=BATCH, sort="name_asc")
    lists = {"name_asc": http.get("/api/v1/attractions", query_string=params).get_json()["data"]["items"]}
    stats = {}
    for entry in dataset["data"]["available_statistics"]:
        if entry["metric"] != "attraction_count" or entry["scope"] not in ("province", "city", "grade"):
            continue
        params = {k: v for k, v in entry.items() if v is not None}
        if entry["scope"] == "city":
            params["sort"] = "count_desc"
        reply = http.get("/api/v1/statistics", query_string=dict(params, batch_id=BATCH))
        if reply.status_code != 200:
            raise ValueError(reply.get_json())
        stats[entry["metric"] + "|" + entry["scope"]] = reply.get_json()["data"]["items"]
    return dict(dataset=dataset, details=details, results=results, lists=lists, stats=stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output
    npm = "npm.cmd" if os.name == "nt" else "npm"
    subprocess.run([npm, "run", "build", "--", "--mode", "offline"], cwd=ROOT / "frontend", check=True)
    assets = ROOT / ".runtime/web-preview"
    js = (assets / "preview.iife.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
    css = (assets / "preview.css").read_text(encoding="utf-8")
    blob = json.dumps(recordings(), ensure_ascii=False, separators=(",", ":")).encode()
    data = base64.b64encode(gzip.compress(blob, mtime=0)).decode()
    html = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1"><title>山河图鉴 · 离线演示</title>'
            f'<style>{css}</style><body><div id="app">正在打开山河图鉴…</div>'
            f'<script type="application/octet-stream" id="recordings">{data}</script><script>{js}</script></body></html>')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
