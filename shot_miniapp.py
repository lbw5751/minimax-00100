
from playwright.sync_api import sync_playwright
from PIL import Image
tabs=["home","quote","flow","hold","short","signal"]
dets=["kline","rel","hsgt","south","short"]
def compose(paths, out, W=360, gap=18):
    ims=[Image.open(p) for p in paths]
    sc=[im.resize((W,int(im.height*W/im.width))) for im in ims]
    H=max(i.height for i in sc)
    canvas=Image.new("RGB",(W*len(sc)+gap*(len(sc)+1), H+gap*2),(233,237,243))
    x=gap
    for im in sc:
        canvas.paste(im,(x,gap)); x+=W+gap
    canvas.save(out); print(out, canvas.size)

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":430,"height":932}, device_scale_factor=2)
    pg.goto("file:///workspace/mmx/minimax_miniapp.html")
    pg.wait_for_timeout(900)
    pg.add_style_tag(content=".nav{position:static !important;left:auto !important;transform:none !important;max-width:none !important;width:auto !important;margin-top:6px}.app{padding-bottom:0 !important}")
    paths=[]
    for t in tabs:
        pg.evaluate("t => { document.querySelectorAll('.nav button').forEach(x=>x.classList.toggle('on', x.dataset.t===t)); document.querySelectorAll('.page').forEach(p=>p.classList.remove('active')); document.getElementById('p-'+t).classList.add('active'); window.scrollTo(0,0); }", t)
        pg.wait_for_timeout(250)
        path=f"/workspace/mmx/miniapp_{t}.png"
        pg.screenshot(path=path, full_page=True)
        paths.append(path)
        print(t, pg.evaluate("document.documentElement.scrollHeight"))
    compose(paths, "/workspace/mmx/minimax_miniapp_preview.png")
    # 详情页（嵌套层）
    pg.add_style_tag(content=".app{display:none !important}.detail{position:static !important;transform:none !important;height:auto !important;overflow:visible !important;max-width:430px !important;box-shadow:none !important;display:none}.detail.on{display:block !important}.dhead{position:static !important}")
    dpaths=[]
    for d in dets:
        pg.evaluate("d => { document.querySelectorAll('.detail').forEach(x=>x.classList.remove('on')); document.getElementById('d-'+d).classList.add('on'); window.scrollTo(0,0); }", d)
        pg.wait_for_timeout(250)
        path=f"/workspace/mmx/miniapp_detail_{d}.png"
        pg.screenshot(path=path, full_page=True)
        dpaths.append(path)
        print("detail", d, pg.evaluate("document.documentElement.scrollHeight"))
    compose(dpaths, "/workspace/mmx/minimax_miniapp_detail_preview.png")
    b.close()
print("done")
