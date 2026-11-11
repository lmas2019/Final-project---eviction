"""Inspect public dashboard in a new, unsigned-in browser context; no challenges solved."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/211_collector';OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True)
    context=browser.new_context(accept_downloads=True)
    page=context.new_page()
    response=page.goto('https://ct.211counts.org/',wait_until='domcontentloaded',timeout=45000)
    page.wait_for_timeout(2000)
    body=page.locator('body').inner_text()
    challenge=(response.status==403 if response else False) or 'Just a moment' in page.title() or 'Verify you are human' in body
    result={'url':page.url,'http_status':response.status if response else None,'title':page.title(),'challenge_detected':challenge,'fresh_unsigned_in_context':True,'text_excerpt':body[:1200]}
    if not challenge:
        (OUT/'public_dashboard.html').write_text(page.content(),encoding='utf8')
        result['inputs']=page.locator('input,select,button').evaluate_all('(els)=>els.map(e=>({tag:e.tagName,id:e.id,name:e.name,type:e.type,text:e.textContent.slice(0,100)}))')
    page.screenshot(path=str(OUT/'public_dashboard_probe.png'))
    (OUT/'browser_probe.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
    browser.close()
