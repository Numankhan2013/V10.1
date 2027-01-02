#!/usr/bin/env python3
"""Lossless copies of PrepLadder's linked figures in the private R2 bucket `nk-qbank-figure-copies`.

  prepladder_figure_copies.py copy <folder>     # download, convert, check pixel by pixel; resumable
  prepladder_figure_copies.py upload <folder>   # upload what is missing (CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN)
  prepladder_figure_copies.py check             # every listed copy is in the bucket, with its size and MD5

`copy` writes data/Prepladder/qbank/figure_copies.json once every figure has a copy. PNG and still
GIF files become lossless WebP; JPEG files, animations and anything WebP would not shrink stay as
they are. The site's Worker (anatomy_pdf_worker.mjs) serves them at /figures/<name>."""
import hashlib, io, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QBANK = ROOT / "data/Prepladder/qbank"
MANIFEST = QBANK / "figure_copies.json"
BUCKET = "nk-qbank-figure-copies"
TYPES = {"webp": "image/webp", "png": "image/png", "jpg": "image/jpeg", "gif": "image/gif"}
EXTENSION = {"PNG": "png", "JPEG": "jpg", "GIF": "gif", "WEBP": "webp"}
FREE = 9.8e9  # R2 stores 10 GB for free


def links() -> list[str]:
    return sorted({f["url"] for p in QBANK.glob("*/visuals.json") for f in json.loads(p.read_text(encoding="utf-8"))["figures"]})


def convert(raw: bytes) -> tuple[bytes, str]:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    image = Image.open(io.BytesIO(raw))
    image.load()
    kind = EXTENSION[image.format]
    still = image.format in ("PNG", "GIF") and not getattr(image, "is_animated", False)
    if still and image.mode in ("1", "L", "P", "RGB", "RGBA", "LA") and max(image.size) <= 16383:
        pixels = image.convert("RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB")
        profile = {"icc_profile": image.info["icc_profile"]} if image.info.get("icc_profile") else {}
        out = io.BytesIO()
        pixels.save(out, "WEBP", lossless=True, quality=60, method=3, exact=True, **profile)
        back = Image.open(io.BytesIO(out.getvalue())).convert(pixels.mode)
        if out.tell() < len(raw) and back.size == pixels.size and back.tobytes() == pixels.tobytes():
            return out.getvalue(), "webp"
    return raw, kind


def copy_one(job: tuple[str, str]) -> dict:
    url, folder = job
    for wait in (1, 2, 4, 8, None):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            break
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)
    data, kind = convert(raw)
    name = f'{url.rsplit("/", 1)[1].rsplit(".", 1)[0]}.{kind}'
    (Path(folder) / name).write_bytes(data)
    return {"url": url, "name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "md5": hashlib.md5(data).hexdigest()}


def copy(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "copies.jsonl"
    done = {r["url"]: r for r in map(json.loads, log.open())} if log.exists() else {}
    with ProcessPoolExecutor() as pool, log.open("a") as out:
        for row in pool.map(copy_one, [(u, str(folder)) for u in links() if u not in done]):
            out.write(json.dumps(row) + "\n")
            out.flush()
            done[row["url"]] = row
    write_manifest(done)


def write_manifest(done: dict[str, dict]) -> None:
    rows = {u: {k: done[u][k] for k in ("name", "bytes", "sha256", "md5")} for u in links()}
    names = [r["name"].rsplit(".", 1)[0] for r in rows.values()]
    assert len(names) == len(set(names)), "two figures share a name"
    MANIFEST.write_text('{"bucket":"%s","figures":{\n' % BUCKET + ",\n".join(f"{json.dumps(u)}:{json.dumps(r, separators=(',', ':'))}" for u, r in rows.items()) + "\n}}\n", encoding="utf-8")
    print(f"FIGURE_COPIES_OK figures={len(rows)} bytes={sum(r['bytes'] for r in rows.values())}")


def api(path: str, data: bytes | None = None, kind: str = "") -> dict:
    base = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CLOUDFLARE_ACCOUNT_ID']}/r2/buckets/{BUCKET}/objects"
    headers = {"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"], **({"Content-Type": kind} if kind else {})}
    for wait in (5, 20, 60, 60, None):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(base + path, data=data, method="PUT" if data is not None else "GET", headers=headers), timeout=120).read())
        except OSError as error:
            if wait is None or getattr(error, "code", 500) in (400, 401, 403, 404):
                raise
            time.sleep(wait)


def stored() -> dict[str, dict]:
    found, cursor = {}, ""
    while True:
        page = api(f"?per_page=1000{cursor}")
        found |= {o["key"]: o for o in page["result"]}
        info = page.get("result_info") or {}
        if not info.get("is_truncated"):
            return found
        cursor = "&cursor=" + urllib.request.quote(info["cursor"], safe="")


def missing(rows: dict[str, dict]) -> list[dict]:
    found = stored()
    return [r for r in rows.values() if r["name"] not in found or int(found[r["name"]]["size"]) != r["bytes"] or found[r["name"]]["etag"].strip('"') != r["md5"]]


def main() -> None:
    action = sys.argv[1]
    if action == "copy":
        return copy(Path(sys.argv[2]))
    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))["figures"]
    if action == "upload":
        if sum(r["bytes"] for r in rows.values()) > FREE:
            raise SystemExit("The copies would not fit in R2's free storage")

        def put(row: dict) -> None:
            api("/" + row["name"], (Path(sys.argv[2]) / row["name"]).read_bytes(), TYPES[row["name"].rsplit(".", 1)[1]])
            time.sleep(1)  # four workers stay under 1,200 API calls in five minutes
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(put, missing(rows)))
    lost = missing(rows)
    if lost:
        raise SystemExit(f"{len(lost)} copies missing or different, first {lost[0]['name']}")
    print(f"FIGURE_COPIES_STORED_OK figures={len(rows)}")


if __name__ == "__main__":
    main()
