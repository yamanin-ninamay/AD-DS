#!/usr/bin/env python3
"""Read-only QA probe: drive headless Chromium over CDP against the built site."""
import json, os, subprocess, time, base64, sys
import requests
from websockets.sync.client import connect

SITE = "/tmp/opencode/adkb/site"
OUT = "/tmp/opencode/adkb/qa/screens"
PORT = 8123
CDP = 9223
os.makedirs(OUT, exist_ok=True)

server = subprocess.Popen(["python3", "-m", "http.server", str(PORT), "--bind", "127.0.0.1", "--directory", SITE],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
chrome = subprocess.Popen([
    "/tmp/playwright-browsers/chromium-1243/chrome-linux64/chrome", "--headless=new", "--no-sandbox",
    "--disable-gpu", "--hide-scrollbars", "--remote-debugging-port=%d" % CDP,
    "--remote-allow-origins=*", "--user-data-dir=/tmp/opencode/adkb/qa/.chrome-profile",
    "--window-size=1440,900", "about:blank"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

try:
    for _ in range(50):
        try:
            targets = requests.get("http://127.0.0.1:%d/json" % CDP, timeout=1).json()
            page_t = next(t for t in targets if t["type"] == "page")
            break
        except Exception:
            time.sleep(0.2)
    ws = connect(page_t["webSocketDebuggerUrl"], max_size=20_000_000, open_timeout=10)
    seq = [0]
    events = []

    def cmd(method, params=None, timeout=20):
        seq[0] += 1
        i = seq[0]
        ws.send(json.dumps({"id": i, "method": method, "params": params or {}}))
        end = time.time() + timeout
        while time.time() < end:
            msg = json.loads(ws.recv(timeout=max(0.1, end - time.time())))
            if msg.get("id") == i:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})
            events.append(msg)
        raise TimeoutError(method)

    def ev(js, timeout=20):
        r = cmd("Runtime.evaluate", {"expression": js, "returnByValue": True, "awaitPromise": True}, timeout)
        if "exceptionDetails" in r:
            return {"EXCEPTION": r["exceptionDetails"].get("text"), "detail": str(r["exceptionDetails"])[:400]}
        return r.get("result", {}).get("value")

    def navigate(url):
        cmd("Page.navigate", {"url": url})
        time.sleep(1.2)

    def shot(path, capture_beyond=False):
        r = cmd("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": capture_beyond})
        open(path, "wb").write(base64.b64decode(r["data"]))

    cmd("Runtime.enable")
    cmd("Page.enable")
    cmd("Log.enable")

    result = {}
    def dump():
        with open("/tmp/opencode/adkb/qa/probe-partial.json", "w") as fh:
            json.dump(result, fh, indent=2, ensure_ascii=False)
    base = "http://127.0.0.1:%d/" % PORT
    navigate(base + "index.html")
    time.sleep(2.5)

    # --- diagram rendering on home ---
    result["home"] = ev("""({
      title: document.title,
      mermaidBlocks: document.querySelectorAll('code.language-mermaid').length,
      renderedSvg: document.querySelectorAll('.mermaid svg').length,
      svgAnchors: [...document.querySelectorAll('.mermaid svg a')].map(a=>({href:a.getAttribute('href')||a.getAttribute('xlink:href'),text:a.textContent.trim().slice(0,45)})),
      diagramSourceDetails: document.querySelectorAll('details.diagram-source').length,
      mermaidVersion: (typeof window.mermaid==='undefined')?null:(window.mermaid.version||'unknown'),
      bodyScrollWidth: document.body.scrollWidth, innerWidth: window.innerWidth
    })""")

    # --- search behaviour ---
    def search(q):
        return ev("""(function(){
          var i=document.getElementById('site-search'); i.value=%s; i.dispatchEvent(new Event('input',{bubbles:true}));
          var box=document.getElementById('search-results');
          return {hidden:box.hidden, n:box.querySelectorAll('.search-result').length,
            active:box.querySelectorAll('.search-result.active').length,
            items:[...box.querySelectorAll('.search-result')].slice(0,4).map(a=>({t:a.querySelector('.sr-title').textContent,s:a.querySelector('.sr-section').textContent,href:a.getAttribute('href')}))};
        })()""" % json.dumps(q))

    result["search"] = {q: search(q) for q in
                        ["LSDOU", "DACL", "RSoP", "BloodHound", "AD CS", "SACL", "gpresult", "GPO scope", "zzzznotfound"]}
    result["search_slash"] = ev("""(function(){document.getElementById('site-search').blur();document.dispatchEvent(new KeyboardEvent('keydown',{key:'/',bubbles:true}));return document.activeElement.id;})()""")
    # arrow-down then Enter navigation
    ev("""(function(){var i=document.getElementById('site-search');i.value='LSDOU';i.dispatchEvent(new Event('input',{bubbles:true}));
      i.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowDown',bubbles:true,cancelable:true}));
      return document.querySelectorAll('.search-result.active')[0].textContent.slice(0,60);})()""")
    result["search_arrow_active"] = ev("""[...document.querySelectorAll('.search-result')].findIndex(a=>a.classList.contains('active'))""")
    ev("""document.getElementById('site-search').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))""")
    time.sleep(1)
    result["search_enter_url"] = ev("location.pathname")
    result["search_enter_h1"] = ev("document.querySelector('h1') && document.querySelector('h1').textContent.trim()")
    dump()

    # --- diagram page rendering + scroll screenshot ---
    navigate(base + "kerberos-architecture.html")
    time.sleep(2)
    result["kerberos"] = ev("""({
      svg:document.querySelectorAll('.mermaid svg').length,
      anchors:document.querySelectorAll('.mermaid svg a').length,
      source:document.querySelectorAll('details.diagram-source pre').length,
      sourceText:(document.querySelector('details.diagram-source pre')||{}).textContent?.slice(0,120),
      caption:[...document.querySelectorAll('p')].filter(p=>p.textContent.startsWith('Figure:')).length,
      refs:document.querySelectorAll('.page-refs li').length,
      toc:document.querySelectorAll('.context .toc a').length,
      pageNav:[...document.querySelectorAll('.page-nav a')].map(a=>a.getAttribute('href')),
      overflow:document.body.scrollWidth>window.innerWidth
    })""")
    ev("""(function(){var d=document.querySelector('.mermaid');d.scrollIntoView({block:'center'});return d.getBoundingClientRect().top;})()""")
    time.sleep(0.4)
    shot(OUT + "/kerberos-diagram-1440x900.png")
    dump()

    # --- tablet ---
    cmd("Emulation.setDeviceMetricsOverride", {"width": 1024, "height": 768, "deviceScaleFactor": 1, "mobile": False})
    navigate(base + "kerberos-architecture.html")
    time.sleep(1.5)
    result["tablet"] = ev("""({
      layoutCols:getComputedStyle(document.querySelector('.layout')).gridTemplateColumns,
      contextDisplay:getComputedStyle(document.querySelector('.context')).display,
      mobileToc:getComputedStyle(document.querySelector('.mobile-toc')).display,
      sidebarDisplay:getComputedStyle(document.querySelector('#sidebar')).display,
      menuToggle:getComputedStyle(document.querySelector('.menu-toggle')).display,
      overflow:document.body.scrollWidth>window.innerWidth, scrollWidth:document.body.scrollWidth, innerWidth:innerWidth
    })""")
    shot(OUT + "/kerberos-1024x768.png")
    dump()

    # --- mobile ---
    cmd("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True})
    navigate(base + "index.html")
    time.sleep(1.8)
    result["mobile"] = ev("""({
      layoutCols:getComputedStyle(document.querySelector('.layout')).gridTemplateColumns,
      sidebarDisplay:getComputedStyle(document.querySelector('#sidebar')).display,
      contextDisplay:getComputedStyle(document.querySelector('.context')).display,
      mobileToc:getComputedStyle(document.querySelector('.mobile-toc')).display,
      topLinks:getComputedStyle(document.querySelector('.top-links')).display,
      menuToggle:getComputedStyle(document.querySelector('.menu-toggle')).display,
      overflow:document.body.scrollWidth>window.innerWidth, scrollWidth:document.body.scrollWidth, innerWidth:innerWidth,
      tocCount:document.querySelectorAll('.mobile-toc .toc a').length
    })""")
    ev("""document.getElementById('menu-toggle').click()""")
    time.sleep(0.3)
    result["mobile_sidebar_open"] = ev("""({
      expanded:document.getElementById('menu-toggle').getAttribute('aria-expanded'),
      display:getComputedStyle(document.getElementById('sidebar')).display,
      rect:(function(){var r=document.getElementById('sidebar').getBoundingClientRect();return {top:r.top,width:r.width,height:r.height}})(),
      navSections:document.querySelectorAll('.nav-section').length
    })""")
    shot(OUT + "/home-mobile-sidebar-open-390x844.png")
    # mobile TOC open + screenshot
    ev("""document.getElementById('menu-toggle').click();document.querySelector('.mobile-toc').open=true;window.scrollTo(0,0)""")
    time.sleep(0.2)
    shot(OUT + "/home-mobile-toc-open-390x844.png")
    # mobile diagram screenshot
    ev("""document.querySelector('.mobile-toc').open=false;(function(){var d=document.querySelector('.mermaid');if(d)d.scrollIntoView({block:'start'});})()""")
    time.sleep(0.3)
    shot(OUT + "/home-mobile-diagram-390x844.png")

    dump()

    try:
        # --- search results overlay screenshot (desktop) ---
        cmd("Emulation.clearDeviceMetricsOverride")
        navigate(base + "index.html")
        time.sleep(1.0)
        ev("""(function(){var i=document.getElementById('site-search');i.value='LSDOU';i.dispatchEvent(new Event('input',{bubbles:true}));i.focus();})()""", 60)
        time.sleep(0.3)
        shot(OUT + "/home-search-results-1440x900.png")
        dump()
    except Exception as e:
        result["search_overlay_error"] = str(e)[:200]

    # --- glossary / references / diagram index sanity ---
    for name in ["glossary", "references", "diagram-index", "about"]:
        try:
            navigate(base + name + ".html")
            time.sleep(0.6)
            result[name] = ev("""({
              h1:document.querySelector('h1')?.textContent.trim(),
              rows:document.querySelectorAll('table tbody tr').length,
              internalLinks:[...document.querySelectorAll('main a[href$=".html"]')].length,
              overflow:document.body.scrollWidth>window.innerWidth
            })""", 60)
            shot(OUT + "/%s-1440x900.png" % name)
            dump()
        except Exception as e:
            result[name] = {"ERROR": str(e)[:200]}

    try:
        # --- file:// behaviour ---
        cmd("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        navigate("file://" + SITE + "/index.html")
        time.sleep(1.5)
        result["file_protocol"] = ev("""(function(){
          var i=document.getElementById('site-search');i.value='LSDOU';i.dispatchEvent(new Event('input',{bubbles:true}));
          return {hidden:document.getElementById('search-results').hidden,text:document.getElementById('search-results').textContent.trim().slice(0,100),
                  svg:document.querySelectorAll('.mermaid svg').length};
        })()""", 60)
        dump()
    except Exception as e:
        result["file_protocol_error"] = str(e)[:200]

    # --- console errors collected ---
    result["console_errors"] = [str(e)[:400] for e in events if e.get("method") in ("Runtime.exceptionThrown", "Log.entryAdded")
                                and ("error" in json.dumps(e).lower() or "exception" in e.get("method", "").lower())][:12]
    dump()
    print(json.dumps(result, indent=2, ensure_ascii=False))
finally:
    try:
        ws.close()
    except Exception:
        pass
    chrome.terminate()
    server.terminate()
    try:
        chrome.wait(timeout=5)
        server.wait(timeout=5)
    except Exception:
        chrome.kill(); server.kill()
