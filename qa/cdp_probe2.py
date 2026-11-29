#!/usr/bin/env python3
"""Second read-only CDP probe: mobile search overlay, multi-term queries, file:// search."""
import json, os, subprocess, time, base64
import requests
from websockets.sync.client import connect
SITE="/tmp/opencode/adkb/site"; OUT="/tmp/opencode/adkb/qa/screens"; P=8124; C=9224
server=subprocess.Popen(["python3","-m","http.server",str(P),"--bind","127.0.0.1","--directory",SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
chrome=subprocess.Popen(["/tmp/playwright-browsers/chromium-1243/chrome-linux64/chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--remote-debugging-port=%d"%C,"--remote-allow-origins=*","--user-data-dir=/tmp/opencode/adkb/qa/.chrome-profile2","--window-size=390,844","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            t=next(x for x in requests.get("http://127.0.0.1:%d/json"%C,timeout=1).json() if x["type"]=="page"); break
        except Exception: time.sleep(.2)
    ws=connect(t["webSocketDebuggerUrl"],max_size=20_000_000,open_timeout=10); seq=[0]
    def cmd(m,p=None):
        seq[0]+=1; i=seq[0]; ws.send(json.dumps({"id":i,"method":m,"params":p or {}}))
        while True:
            x=json.loads(ws.recv(timeout=30))
            if x.get("id")==i:
                if "error" in x: raise RuntimeError(x["error"])
                return x.get("result",{})
    def ev(js):
        r=cmd("Runtime.evaluate",{"expression":js,"returnByValue":True,"awaitPromise":True})
        return r.get("result",{}).get("value")
    def nav(url): cmd("Page.navigate",{"url":url}); time.sleep(1.5)
    def shot(path): open(path,"wb").write(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
    cmd("Runtime.enable"); cmd("Page.enable")
    cmd("Emulation.setDeviceMetricsOverride",{"width":390,"height":844,"deviceScaleFactor":1,"mobile":True})
    nav("http://127.0.0.1:%d/index.html"%P)
    def search(q):
        return ev("""(function(){var i=document.getElementById('site-search');i.value=%s;i.dispatchEvent(new Event('input',{bubbles:true}));i.focus();
          var b=document.getElementById('search-results');var r=b.getBoundingClientRect();
          return {n:b.querySelectorAll('.search-result').length,hidden:b.hidden,
            box:{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)},
            vw:innerWidth,vh:innerHeight,
            first:[...b.querySelectorAll('.search-result')].slice(0,3).map(a=>a.querySelector('.sr-title').textContent)};})()"""%json.dumps(q))
    out={}
    for q in ["DACL inheritance","Kerberos ticket","GPO scope","rsop","LSDOU"]:
        out[q]=search(q)
    time.sleep(.3); shot(OUT+"/home-search-mobile-390x844.png")
    print(json.dumps(out,indent=2))
    del ws
finally:
    chrome.terminate(); server.terminate()
    try: chrome.wait(timeout=5); server.wait(timeout=5)
    except Exception: chrome.kill(); server.kill()
