#!/usr/bin/env python3
import json,subprocess,time,requests
from websockets.sync.client import connect
C=9225
chrome=subprocess.Popen(["/tmp/playwright-browsers/chromium-1243/chrome-linux64/chrome","--headless=new","--no-sandbox","--disable-gpu","--remote-debugging-port=%d"%C,"--remote-allow-origins=*","--user-data-dir=/tmp/opencode/adkb/qa/.chrome-profile3","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            t=next(x for x in requests.get("http://127.0.0.1:%d/json"%C,timeout=1).json() if x["type"]=="page");break
        except Exception: time.sleep(.2)
    ws=connect(t["webSocketDebuggerUrl"],max_size=20_000_000,open_timeout=10);seq=[0]
    def cmd(m,p=None):
        seq[0]+=1;i=seq[0];ws.send(json.dumps({"id":i,"method":m,"params":p or {}}))
        while True:
            x=json.loads(ws.recv(timeout=30))
            if x.get("id")==i:return x.get("result",{})
    def ev(js):return cmd("Runtime.evaluate",{"expression":js,"returnByValue":True}).get("result",{}).get("value")
    cmd("Runtime.enable")
    cmd("Page.navigate",{"url":"file:///tmp/opencode/adkb/site/index.html"});time.sleep(2)
    print(json.dumps(ev("""(function(){var i=document.getElementById('site-search');i.value='LSDOU';i.dispatchEvent(new Event('input',{bubbles:true}));var b=document.getElementById('search-results');return {hidden:b.hidden,text:b.textContent.trim(),svg:document.querySelectorAll('.mermaid svg').length};})()"""),indent=2))
finally:
    chrome.terminate()
    try:chrome.wait(timeout=5)
    except Exception:chrome.kill()
