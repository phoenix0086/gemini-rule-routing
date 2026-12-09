#!/usr/bin/env python3
"""Check anonymous Gemini-related endpoints through an explicit proxy."""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from urllib.parse import urlsplit


# Login is verified. Product hosts were present in Gemini.app / agy string tables.
# Anonymous GETs may return 3xx/4xx; transport_reachable only means an HTTP response arrived.
ENDPOINTS = (
    ("google_login", "https://accounts.google.com/", "GET"),
    ("gemini_web", "https://gemini.google.com/", "GET"),
    ("bard_web", "https://bard.google.com/", "GET"),
    ("aistudio", "https://aistudio.google.com/", "GET"),
    (
        "oauth2_googleapis",
        "https://oauth2.googleapis.com/",
        "GET",
    ),
)


def check_endpoint(curl, proxy, timeout, name, url, method):
    command = [
        curl,
        "--disable",
        "--silent",
        "--show-error",
        "--proxy",
        proxy,
        "--noproxy",
        "localhost",
        "--max-time",
        str(timeout),
        "--output",
        os.devnull,
        "--write-out",
        "%{http_code}\t%{time_total}",
    ]
    if method == "POST":
        command.extend(["--header", "Content-Type: application/json", "--data", "{}"])
    command.append(url)

    result = {
        "endpoint": name,
        "http_status": None,
        "seconds": None,
        "curl_exit_code": None,
        "transport_reachable": False,
    }
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout + 3,
            check=False,
        )
    except subprocess.TimeoutExpired:
        result["error"] = "curl_process_timeout"
        return result
    except OSError:
        result["error"] = "curl_could_not_start"
        return result

    result["curl_exit_code"] = completed.returncode
    try:
        status, seconds = completed.stdout.strip().split("\t")
        result["http_status"] = int(status)
        result["seconds"] = float(seconds)
    except ValueError:
        result["error"] = "curl_output_unavailable"
        return result

    result["transport_reachable"] = (
        completed.returncode == 0 and 100 <= result["http_status"] <= 599
    )
    if completed.returncode:
        result["error"] = "curl_transport_error"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proxy", default="http://127.0.0.1:7890")
    parser.add_argument("--timeout", type=float, default=12)
    args = parser.parse_args()
    try:
        proxy = urlsplit(args.proxy)
        valid_proxy = proxy.scheme in {"http", "https", "socks5", "socks5h"}
        valid_proxy = valid_proxy and bool(proxy.hostname) and bool(proxy.port)
    except ValueError:
        valid_proxy = False
    if not valid_proxy:
        parser.error("--proxy requires an HTTP(S) or SOCKS5 URL with host and port")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a finite positive number")

    curl = shutil.which("curl.exe" if os.name == "nt" else "curl")
    if not curl:
        parser.error("curl is required; on Windows use curl.exe")

    results = [
        check_endpoint(curl, args.proxy, args.timeout, *endpoint)
        for endpoint in ENDPOINTS
    ]
    print(
        json.dumps(
            {
                "checks": results,
                "authentication_verified": False,
                "model_reply_verified": False,
                "tun_capture_verified": False,
                "notes": "Native Gemini.app should be validated in-app; PROCESS-NAME rules need TUN.",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if all(item["transport_reachable"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
