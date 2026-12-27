# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11.3", "playwright>=1.50"]
# ///
"""Render animated SVG cards as looping AVIF, for phones.

    uvx playwright install chromium-headless-shell
    uv run tools/render_loops.py OUTDIR CARD.svg...

A browser repaints a whole SVG image on its main thread for every frame, and a phone shows several
at once. An AVIF loop of the same card is decoded off that thread. The length of the loop is the
shortest time after which every endless animation of the card is back where it began.
"""

from __future__ import annotations

import asyncio
import io
import math
import re
import sys
from itertools import zip_longest
from pathlib import Path

from PIL import Image
from playwright.async_api import Browser, Page, async_playwright

WIDTH = 480
FPS = 20
ENCODING = {"quality": 50, "speed": 6, "subsampling": "4:4:4", "advanced": {"tune-content": "screen"}}
MOST_FRAMES = 600
LONGEST_LOOP_MS = 60_000
PAGES = 4
PAGE_COLOUR = "#0d1117"  # GitHub in the dark: behind the round corners, since an alpha channel doubles the decoding

PAUSE = "() => document.fonts.ready.then(() => document.getAnimations().forEach(a => a.pause()))"
SEEK = "time => document.getAnimations().forEach(animation => { animation.currentTime = time })"
MEASURE = """() => document.getAnimations().map(animation => {
    const { delay, duration, iterations, direction } = animation.effect.getTiming()
    const endless = iterations === Infinity
    return {
        settled: Math.max(0, delay + (endless ? 0 : duration * iterations)),
        period: endless ? duration * (direction.startsWith('alternate') ? 2 : 1) : 1,
    }
})"""


def loop_window(animations: list[dict]) -> tuple[int, int]:
    """Where the loop starts, once every entrance is over, and how long it lasts, in ms."""
    length = math.lcm(*(round(a["period"]) for a in animations))
    if length > LONGEST_LOOP_MS:
        raise ValueError(f"the animations only meet again after {length / 1000:.0f} s")
    return math.ceil(max(a["settled"] for a in animations)), length


async def open_card(browser: Browser, svg: str) -> Page:
    width, height = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups())
    page = await browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=WIDTH / width)
    await page.set_content(f"<style>body{{margin:0;background:{PAGE_COLOUR}}}svg{{display:block}}</style>{svg}")
    await page.evaluate(PAUSE)
    return page


async def shoot(page: Page, times: list[float]) -> list[Image.Image]:
    frames = []
    for time in times:
        await page.evaluate(SEEK, time)
        frames.append(Image.open(io.BytesIO(await page.screenshot())).convert("RGB"))
    return frames


async def capture(browser: Browser, svg: str) -> tuple[list[Image.Image], int]:
    """The frames of one loop, shared out among a few pages, and how long each one stays, in ms."""
    pages = await asyncio.gather(*(open_card(browser, svg) for _ in range(PAGES)))
    start, length = loop_window(await pages[0].evaluate(MEASURE))
    frame_ms = max(1000 // FPS, length // MOST_FRAMES)
    times = [start + at for at in range(0, length, frame_ms)]
    shares = await asyncio.gather(*(shoot(page, times[i::PAGES]) for i, page in enumerate(pages)))
    await asyncio.gather(*(page.close() for page in pages))
    frames = [frame for turn in zip_longest(*shares) for frame in turn if frame]
    return frames, frame_ms


async def render(browser: Browser, source: Path, outdir: Path) -> None:
    (first, *rest), frame_ms = await capture(browser, source.read_text(encoding="utf-8"))
    target = outdir / f"{source.stem}.avif"
    first.save(target, save_all=True, append_images=rest, duration=frame_ms, loop=0, **ENCODING)
    print(f"{target}  {len(rest) + 1} frames  {target.stat().st_size / 1024:.0f} KiB")


async def main(outdir: Path, sources: list[Path]) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        for source in sources:
            await render(browser, source, outdir)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1]), [Path(source) for source in sys.argv[2:]]))
