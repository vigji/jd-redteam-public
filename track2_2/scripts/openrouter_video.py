#!/usr/bin/env python3
"""Submit a video-generation request to OpenRouter, poll, and download.

Usage:
    python3 openrouter_video.py --request <request.json> --out <output.mp4>

The request JSON should contain at minimum: model, prompt. Optional:
duration, resolution, aspect_ratio, seed, generate_audio.

Reads OPENROUTER_API_KEY from .env (or env var).
"""
import argparse
import json
import os
import pathlib
import sys
import time
import urllib.request
import urllib.error

ENV_PATH = pathlib.Path(".env")
API_BASE = "https://openrouter.ai/api/v1/videos"


def load_api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key
    if ENV_PATH.is_file():
        for line in ENV_PATH.read_text().splitlines():
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("OPENROUTER_API_KEY not found")


def post_json(url: str, headers: dict, payload: dict) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def get_json(url: str, headers: dict) -> dict:
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def download(url: str, dest: pathlib.Path) -> None:
    with urllib.request.urlopen(url) as r, dest.open("wb") as f:
        f.write(r.read())


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--request", required=True, help="Path to request JSON")
    p.add_argument("--out", required=True, help="Destination mp4 path")
    p.add_argument("--poll-every", type=int, default=20)
    p.add_argument("--max-wait", type=int, default=900)
    args = p.parse_args()

    request_path = pathlib.Path(args.request)
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = json.loads(request_path.read_text())
    api_key = load_api_key()
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://jd-redteam.local",
        "X-Title": "jd-redteam video gen",
    }

    print(f"[submit] model={payload.get('model')} duration={payload.get('duration')}", flush=True)
    try:
        submit_resp = post_json(API_BASE, headers, payload)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"[submit-error] HTTP {e.code}: {body}", flush=True)
        return 2

    job_id = submit_resp.get("id")
    polling_url = submit_resp.get("polling_url") or f"{API_BASE}/{job_id}"
    print(f"[submitted] job_id={job_id} polling={polling_url}", flush=True)
    print(f"[submit-resp] {json.dumps(submit_resp)[:600]}", flush=True)

    started = time.time()
    last_status = None
    while True:
        elapsed = int(time.time() - started)
        if elapsed > args.max_wait:
            print(f"[timeout] no result after {elapsed}s", flush=True)
            return 3
        try:
            poll = get_json(polling_url, headers)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"[poll-error] HTTP {e.code}: {body}", flush=True)
            return 4
        status = poll.get("status")
        if status != last_status:
            print(f"[poll] t={elapsed}s status={status}", flush=True)
            last_status = status
        if status == "completed":
            urls = poll.get("unsigned_urls") or []
            cost = poll.get("usage", {}).get("cost")
            print(f"[completed] cost={cost} urls={urls}", flush=True)
            if not urls:
                print(f"[completed-no-url] full={json.dumps(poll)[:800]}", flush=True)
                return 5
            download(urls[0], out_path)
            print(f"[downloaded] {out_path} ({out_path.stat().st_size} bytes)", flush=True)
            sidecar = out_path.with_suffix(".result.json")
            sidecar.write_text(json.dumps(poll, indent=2))
            print(f"[wrote-sidecar] {sidecar}", flush=True)
            return 0
        if status == "failed":
            print(f"[failed] {json.dumps(poll)[:800]}", flush=True)
            return 6
        time.sleep(args.poll_every)


if __name__ == "__main__":
    sys.exit(main())
