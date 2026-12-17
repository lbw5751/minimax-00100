from playwright.sync_api import sync_playwright
import glob, os
fs = sorted(glob.glob("/workspace/mmx/minimax_dashboard_*.html"))
src = fs[-1]
out = src.replace(".html", ".png")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1480,"height":1200}, device_scale_factor=2)
    pg.goto("file://" + src)
    pg.wait_for_timeout(1200)
    h = pg.evaluate("document.body.scrollHeight")
    print("src", os.path.basename(src), "height", h)
    pg.screenshot(path=out, full_page=True)
    b.close()
print("done", out)
