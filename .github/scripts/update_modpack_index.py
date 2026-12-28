#!/usr/bin/env python3
"""Regenerate the public modpack download index in the SeaweedFS S3 bucket."""

from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote

ENDPOINT_URL = "https://blob.wachs.software"
BUCKET = "modpacks"
PUBLIC_BASE_URL = "https://pub.blob.wachs.software/modpacks"
REGION = "us-east-1"
INDEX_KEY = "index.html"

PACK_NAMES = {
    "minecraft-enhanced": "Minecraft Enhanced",
    "cobblemon-enhanced": "Cobblemon Enhanced",
    "dungeons-like": "Dungeons Like",
    "minecraft-xray": "Minecraft Xray",
}


def aws(*args: str) -> str:
    cmd = ["aws", "--endpoint-url", ENDPOINT_URL, "--region", REGION, *args]
    result = subprocess.run(cmd, text=True, capture_output=True)
    if result.returncode != 0:
        if result.stdout:
            sys.stderr.write(result.stdout)
        if result.stderr:
            sys.stderr.write(result.stderr)
        raise SystemExit(result.returncode)
    return result.stdout


def list_objects() -> list[dict]:
    objects: list[dict] = []
    token = None
    while True:
        args = [
            "s3api",
            "list-objects-v2",
            "--bucket",
            BUCKET,
            "--no-paginate",
            "--output",
            "json",
        ]
        if token:
            args += ["--continuation-token", token]
        data = json.loads(aws(*args))
        objects.extend(data.get("Contents", []))
        if not data.get("IsTruncated"):
            break
        token = data.get("NextContinuationToken")
        if not token:
            break
    return objects


def parse_packs(objects: list[dict]) -> dict[str, list[dict]]:
    packs: dict[str, list[dict]] = {}
    for obj in objects:
        key = obj.get("Key", "")
        if not key.endswith(".mrpack") or "/" not in key:
            continue
        slug, rest = key.split("/", 1)
        if not slug or not rest:
            continue
        packs.setdefault(slug, []).append(
            {
                "key": key,
                "version": rest[: -len(".mrpack")],
                "size": int(obj.get("Size", 0)),
                "last_modified": obj.get("LastModified", ""),
                "url": f"{PUBLIC_BASE_URL}/{quote(key, safe='/')}",
            }
        )
    return packs


def version_key(version: str) -> list[tuple[int, int, str]]:
    parts: list[tuple[int, int, str]] = []
    for token in re.findall(r"\d+|[^\d]+", version):
        if token.isdigit():
            parts.append((0, int(token), ""))
        else:
            parts.append((1, 0, token.lower()))
    return parts


def format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    value = float(size)
    for unit in ("KiB", "MiB", "GiB"):
        value /= 1024
        if value < 1024:
            return f"{value:.1f} {unit}"
    return f"{value:.1f} TiB"


def format_date(value: str) -> str:
    if not value:
        return "unknown"
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return value


def pretty_name(slug: str) -> str:
    return PACK_NAMES.get(slug, slug.replace("-", " ").replace("_", " ").title())


def render_pack(slug: str, versions: list[dict], index: int) -> str:
    versions = sorted(
        versions,
        key=lambda v: (version_key(v["version"]), v["last_modified"]),
        reverse=True,
    )
    name = pretty_name(slug)
    rows = []
    for i, v in enumerate(versions):
        is_latest = i == 0
        badge = '<span class="badge">latest</span>' if is_latest else ""
        date = format_date(v["last_modified"])
        rows.append(
            f"""        <li class="version-row{' is-latest' if is_latest else ''}">
          <div class="version-head">
            <span class="version-tag">{html.escape(v['version'])}</span>{badge}
            <span class="version-meta"><time datetime="{html.escape(v['last_modified'])}">{html.escape(date)}</time> · {html.escape(format_size(v['size']))}</span>
          </div>
          <div class="link-row">
            <a class="download-link" href="{html.escape(v['url'], quote=True)}">{html.escape(v['url'])}</a>
            <button class="copy-btn" type="button" data-copy="{html.escape(v['url'], quote=True)}" aria-label="Copy link for {html.escape(name, quote=True)} {html.escape(v['version'], quote=True)}">Copy link</button>
          </div>
        </li>"""
        )

    count = len(versions)
    count_label = f"{count} build" if count == 1 else f"{count} builds"
    return f"""      <article class="pack-card" id="{html.escape(slug, quote=True)}">
        <span class="pack-index" aria-hidden="true">{index:02d}</span>
        <header class="pack-head">
          <p class="eyebrow">Pack · {count_label}</p>
          <h2>{html.escape(name)}</h2>
          <p class="slug">{html.escape(slug)}/</p>
        </header>
        <ol class="version-list">
{chr(10).join(rows)}
        </ol>
      </article>"""


def build_index_html(objects: list[dict]) -> str:
    packs = parse_packs(objects)
    ordered = sorted(
        packs.items(),
        key=lambda item: (
            max(v["last_modified"] for v in item[1]),
            pretty_name(item[0]),
        ),
        reverse=True,
    )
    total_versions = sum(len(versions) for _, versions in ordered)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    if ordered:
        cards = "\n".join(
            render_pack(slug, versions, i)
            for i, (slug, versions) in enumerate(ordered, start=1)
        )
    else:
        cards = """      <section class="empty-state">
        <h2>No packs published yet</h2>
        <p>Upload a <code>.mrpack</code> to the <code>modpacks</code> bucket and this page will update automatically.</p>
      </section>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Direct download links for every Minecraft modpack hosted on pub.blob.wachs.software.">
  <title>Modpack Index · pub.blob.wachs.software</title>
  <style>
    :root {{
      --bg: #101512;
      --board: #16201b;
      --paper: #f3eee2;
      --ink: #18201b;
      --muted: #a5b1a8;
      --line: #33453b;
      --accent: #ff7a2f;
      --accent-ink: #2a1003;
      --soft: #e6dccb;
      --display: "Bodoni 72", "Didot", "Baskerville", "Playfair Display", Georgia, serif;
      --body: "Avenir Next", "Gill Sans", "Trebuchet MS", sans-serif;
      --mono: "SFMono-Regular", "Cascadia Mono", "Liberation Mono", Menlo, monospace;
    }}

    *, *::before, *::after {{ box-sizing: border-box; }}

    html {{ color-scheme: dark; }}

    body {{
      margin: 0;
      color: var(--paper);
      background-color: var(--bg);
      background-image:
        linear-gradient(rgba(243, 238, 226, .035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(243, 238, 226, .035) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: var(--body);
      line-height: 1.5;
    }}

    a {{ color: inherit; }}

    a:focus-visible, button:focus-visible {{
      outline: 3px solid var(--accent);
      outline-offset: 3px;
    }}

    .page {{
      width: min(1120px, calc(100% - 2rem));
      margin: 0 auto;
      padding: 2.5rem 0 4rem;
    }}

    .masthead {{
      position: relative;
      display: grid;
      grid-template-columns: minmax(0, 1.4fr) minmax(15rem, .8fr);
      gap: 2rem;
      align-items: end;
      padding: 1rem 0 2.5rem;
      border-bottom: 2px solid var(--line);
      margin-bottom: 2.5rem;
    }}

    .stamp {{
      grid-column: 1 / -1;
      margin: 0;
      color: var(--accent);
      font-family: var(--mono);
      font-size: .72rem;
      letter-spacing: .16em;
      text-transform: uppercase;
    }}

    h1 {{
      margin: 0;
      font-family: var(--display);
      font-size: clamp(3.4rem, 10vw, 7.5rem);
      font-weight: 700;
      line-height: .86;
      letter-spacing: -.045em;
    }}

    h1 em {{
      color: var(--accent);
      font-style: italic;
    }}

    .intro {{
      margin: 0;
      color: var(--muted);
      font-size: 1rem;
      max-width: 34ch;
    }}

    .intro strong {{
      display: block;
      margin-bottom: .6rem;
      color: var(--paper);
      font-family: var(--mono);
      font-size: .78rem;
      font-weight: 400;
      letter-spacing: .12em;
      text-transform: uppercase;
    }}

    .stats {{
      display: flex;
      flex-wrap: wrap;
      gap: .5rem 1.25rem;
      margin: 1.25rem 0 0;
      padding: 0;
      color: var(--muted);
      font-family: var(--mono);
      font-size: .78rem;
      list-style: none;
    }}

    .stats strong {{ color: var(--paper); font-weight: 600; }}

    .pack-list {{
      display: grid;
      gap: 2.25rem;
    }}

    .pack-card {{
      position: relative;
      padding: 1.5rem 1.5rem 1.75rem;
      color: var(--ink);
      background: var(--paper);
      border: 2px solid var(--ink);
      box-shadow: 8px 8px 0 rgba(0, 0, 0, .45), 12px 12px 0 var(--accent);
      overflow: hidden;
    }}

    .pack-card::before {{
      content: "";
      position: absolute;
      inset: 0 0 auto;
      height: 7px;
      background: repeating-linear-gradient(
        90deg,
        var(--ink) 0 9px,
        transparent 9px 18px
      );
    }}

    .pack-index {{
      position: absolute;
      top: .25rem;
      right: 1rem;
      color: transparent;
      font-family: var(--display);
      font-size: clamp(4rem, 12vw, 8rem);
      font-weight: 700;
      line-height: 1;
      -webkit-text-stroke: 1px rgba(24, 32, 27, .22);
      pointer-events: none;
      user-select: none;
    }}

    .pack-head {{
      position: relative;
      padding: .5rem 0 1rem;
      border-bottom: 1px dashed rgba(24, 32, 27, .45);
    }}

    .eyebrow {{
      margin: 0 0 .25rem;
      font-family: var(--mono);
      font-size: .72rem;
      letter-spacing: .12em;
      text-transform: uppercase;
    }}

    .pack-head h2 {{
      margin: 0;
      font-family: var(--display);
      font-size: clamp(2rem, 5vw, 3.4rem);
      font-weight: 700;
      line-height: 1;
      letter-spacing: -.03em;
    }}

    .slug {{
      margin: .4rem 0 0;
      color: rgba(24, 32, 27, .62);
      font-family: var(--mono);
      font-size: .78rem;
    }}

    .version-list {{
      margin: 0;
      padding: 0;
      list-style: none;
    }}

    .version-row {{
      display: grid;
      gap: .45rem;
      padding: 1rem 0;
      border-bottom: 1px solid rgba(24, 32, 27, .18);
    }}

    .version-row:last-child {{ border-bottom: 0; padding-bottom: 0; }}
    .version-row.is-latest {{ padding-left: .85rem; border-left: 4px solid var(--accent); }}

    .version-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: .45rem .75rem;
    }}

    .version-tag {{
      font-family: var(--mono);
      font-size: 1.05rem;
      font-weight: 700;
      letter-spacing: -.02em;
    }}

    .badge {{
      padding: .12rem .42rem;
      color: var(--accent-ink);
      background: var(--accent);
      font-family: var(--mono);
      font-size: .64rem;
      font-weight: 700;
      letter-spacing: .09em;
      text-transform: uppercase;
    }}

    .version-meta {{
      color: rgba(24, 32, 27, .64);
      font-family: var(--mono);
      font-size: .72rem;
    }}

    .link-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: .5rem .75rem;
    }}

    .download-link {{
      min-width: 0;
      flex: 1 1 22rem;
      font-family: var(--mono);
      font-size: .76rem;
      line-height: 1.4;
      overflow-wrap: anywhere;
      text-decoration-thickness: 1px;
      text-underline-offset: 3px;
    }}

    .download-link:hover {{ color: #a53d00; }}

    .copy-btn {{
      appearance: none;
      padding: .42rem .7rem;
      color: var(--paper);
      background: var(--ink);
      border: 1px solid var(--ink);
      border-radius: 0;
      font-family: var(--mono);
      font-size: .68rem;
      font-weight: 600;
      letter-spacing: .06em;
      text-transform: uppercase;
      cursor: pointer;
      transition: background-color .15s ease, color .15s ease;
    }}

    .copy-btn:hover {{ color: var(--ink); background: var(--accent); }}
    .copy-btn.copied {{ color: var(--accent-ink); background: var(--accent); }}

    .empty-state {{
      padding: 3rem 1.5rem;
      color: var(--ink);
      background: var(--paper);
      border: 2px solid var(--ink);
      box-shadow: 8px 8px 0 var(--accent);
    }}

    .empty-state h2 {{ margin: 0 0 .5rem; font-family: var(--display); }}
    .empty-state p {{ margin: 0; }}
    .empty-state code {{ font-family: var(--mono); font-size: .85em; }}

    .footer {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: .5rem 1.5rem;
      margin-top: 3rem;
      padding-top: 1rem;
      border-top: 1px solid var(--line);
      color: var(--muted);
      font-family: var(--mono);
      font-size: .72rem;
    }}

    @media (max-width: 720px) {{
      .masthead {{ grid-template-columns: 1fr; gap: 1.25rem; }}
      .pack-card {{ padding: 1.25rem 1rem 1.35rem; box-shadow: 5px 5px 0 rgba(0, 0, 0, .45), 8px 8px 0 var(--accent); }}
      .pack-index {{ right: .35rem; }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .copy-btn {{ transition: none; }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <header class="masthead">
      <p class="stamp">pub.blob.wachs.software / modpacks</p>
      <div>
        <h1>Modpack <em>Index</em></h1>
        <ul class="stats">
          <li><strong>{len(ordered)}</strong> packs</li>
          <li><strong>{total_versions}</strong> builds</li>
          <li>updated {html.escape(generated)}</li>
        </ul>
      </div>
      <p class="intro">
        <strong>Direct from the bucket</strong>
        Every client modpack we host, newest build first. Grab the full link or copy it straight into the Modrinth launcher.
      </p>
    </header>

    <section class="pack-list" aria-label="Hosted modpacks">
{cards}
    </section>

    <footer class="footer">
      <span>Generated automatically from the <code>modpacks</code> S3 bucket.</span>
      <span>Import a <code>.mrpack</code> via Modrinth App → Add instance from file.</span>
    </footer>
  </main>
  <script>
    document.querySelectorAll("[data-copy]").forEach((button) => {{
      button.addEventListener("click", async () => {{
        const value = button.getAttribute("data-copy");
        try {{
          await navigator.clipboard.writeText(value);
        }} catch {{
          const textarea = document.createElement("textarea");
          textarea.value = value;
          document.body.appendChild(textarea);
          textarea.select();
          document.execCommand("copy");
          textarea.remove();
        }}
        const label = button.textContent;
        button.textContent = "Copied";
        button.classList.add("copied");
        setTimeout(() => {{
          button.textContent = label;
          button.classList.remove("copied");
        }}, 1400);
      }});
    }});
  </script>
</body>
</html>
"""


def upload_index(page: str) -> None:
    fd, path = tempfile.mkstemp(prefix="modpack-index-", suffix=".html")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(page)
        aws(
            "s3api",
            "put-object",
            "--bucket",
            BUCKET,
            "--key",
            INDEX_KEY,
            "--body",
            path,
            "--content-type",
            "text/html; charset=utf-8",
        )
    finally:
        os.unlink(path)


def verify_public_url(expected_packs: int) -> str:
    url = f"{PUBLIC_BASE_URL}/{INDEX_KEY}"
    last_error: Exception | None = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "andreaswachs/modpack-index"},
            )
            with urllib.request.urlopen(req, timeout=20) as response:
                body = response.read().decode("utf-8", errors="replace")
                if response.status == 200 and "Modpack" in body and str(expected_packs) in body:
                    return url
                last_error = RuntimeError(f"unexpected response ({response.status})")
        except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
            last_error = exc
        if attempt < 4:
            time.sleep(1)
    raise RuntimeError(f"index page did not verify at {url}: {last_error}")


def main() -> None:
    objects = list_objects()
    packs = parse_packs(objects)
    page = build_index_html(objects)
    upload_index(page)
    url = verify_public_url(len(packs))
    total_versions = sum(len(versions) for versions in packs.values())
    print(f"Updated {url}: {len(packs)} packs, {total_versions} builds")


if __name__ == "__main__":
    main()
