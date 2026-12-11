import sys, asyncio, pathlib
from playwright.async_api import async_playwright
SRC = pathlib.Path("/home/claude/view3d"); NM = pathlib.Path("/tmp/npm3/node_modules/three")
CT = {".html": "text/html", ".json": "application/json", ".jpg": "image/jpeg", ".js": "text/javascript"}
async def main(out_prefix, shots):
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                     args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await br.new_page(viewport={"width": 1400, "height": 900})
        logs = []
        pg.on("console", lambda m: logs.append(m.text))
        async def route(r):
            u = r.request.url
            if "cdn.jsdelivr.net/npm/three@0.160.0/" in u:
                f = NM / u.split("three@0.160.0/")[1]
            elif u.startswith("http://local/"):
                f = SRC / (u[len("http://local/"):] or "index.html")
            else:
                return await r.abort()
            await r.fulfill(body=f.read_bytes(), content_type=CT.get(f.suffix, "application/octet-stream"))
        await pg.route("**/*", route)
        await pg.goto("http://local/index.html")
        await pg.wait_for_function("!document.getElementById('load')", timeout=60000)
        for board, v in shots:
            await pg.click(f"button[data-b='{board}']"); await pg.click(f"button[data-v='{v}']")
            await pg.wait_for_timeout(2500)
            await pg.locator("#stage").screenshot(path=f"{out_prefix}_{board}_{v}.png")
        print("\n".join(logs[-5:]))
        await br.close()
shots = [tuple(s.split(":")) for s in sys.argv[2:]]
asyncio.run(main(sys.argv[1], shots))
