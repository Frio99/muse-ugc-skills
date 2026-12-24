"""EvoLink asynchronous media provider (standard library only)."""
import base64
import json
import mimetypes
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

from common import require

API_BASE = "https://api.evolink.ai"
FILES_BASE = "https://files-api.evolink.ai"
POLL_SECONDS = 15
MAX_WAIT_SECONDS = 30 * 60


def request(method, base, path, body=None):
    key = require("EVOLINK_API_KEY", "https://evolink.ai/dashboard/keys")
    req = urllib.request.Request(
        base + path, method=method,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        data=json.dumps(body).encode() if body is not None else None,
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def upload(path):
    path = pathlib.Path(path)
    mime = mimetypes.guess_type(path)[0]
    if mime not in ("image/png", "image/jpeg", "image/webp"):
        raise ValueError(f"Unsupported image type: {path.name}")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    response = request("POST", FILES_BASE, "/api/v1/files/upload/base64",
                       {"base64_data": f"data:{mime};base64,{data}"})
    if not response.get("success") or not response.get("data", {}).get("file_url"):
        raise RuntimeError("EvoLink image upload failed")
    return response["data"]["file_url"]


def image_body(prompt, refs, aspect, size):
    if size not in ("1K", "2K", "4K"):
        raise ValueError("EvoLink image quality must be 1K, 2K or 4K")
    body = {"model": "gemini-3-pro-image-preview", "prompt": prompt,
            "size": aspect, "quality": size}
    if refs:
        body["image_urls"] = [upload(ref) for ref in refs]
    return body


def video_body(prompt, image, duration):
    if not isinstance(duration, int) or isinstance(duration, bool) or not 4 <= duration <= 30:
        raise ValueError("EvoLink Muse Video 2 duration must be an integer from 4 to 30")
    body = {"model": "muse-video-2-text-to-video", "prompt": prompt,
            "duration": duration, "aspect_ratio": "9:16", "quality": "720p"}
    if image:
        body["model"] = "muse-video-2-image-to-video"
        body["image_urls"] = [upload(image)]
    return body


def submit(kind, body):
    result = request("POST", API_BASE, f"/v1/{kind}/generations", body)
    if not result.get("id"):
        raise RuntimeError("EvoLink did not return a task ID; check your dashboard before retrying")
    return result["id"]


def task_detail(task_id):
    return request("GET", API_BASE, "/v1/tasks/" + urllib.parse.quote(task_id, safe=""))


def result_url(task):
    results = task.get("results") or []
    if results and isinstance(results[0], str):
        return results[0]
    data = task.get("result_data") or []
    if data and isinstance(data[0], dict) and data[0].get("url"):
        return data[0]["url"]
    raise RuntimeError("Completed EvoLink task has no result URL")


def wait(task_id):
    deadline = time.monotonic() + MAX_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            task = task_detail(task_id)
        except urllib.error.HTTPError as exc:
            if exc.code != 429 and exc.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        else:
            status = task.get("status")
            if status == "completed":
                return result_url(task)
            if status in ("failed", "cancelled", "canceled", "error"):
                raise RuntimeError(f"EvoLink task {task_id} ended with status {status}")
        time.sleep(POLL_SECONDS)
    raise TimeoutError(f"EvoLink task {task_id} still pending; check it before resubmitting")


def download(url):
    # Result URLs are public/signed; never forward the API key to the media host.
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise ValueError("Invalid EvoLink result URL")
    with urllib.request.urlopen(url, timeout=300) as resp:
        return resp.read(), resp.headers.get_content_type()
