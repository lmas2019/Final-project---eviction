"""Resumable public-dashboard browser collector with fail-closed report validation.

Uses an isolated ephemeral browser context, never an existing browser profile.
No CAPTCHA/challenge solving, proxy rotation, auth storage or hidden API guessing.
UI adapter intentionally stays disabled until the live selectors are verified.
"""
from pathlib import Path
from datetime import date
import argparse,calendar,json,time,shutil
from playwright.sync_api import sync_playwright
from parse_211_report import parse,archive_import,ROOT

OUT=ROOT/'output/211_collector';OUT.mkdir(parents=True,exist_ok=True)
RAW=ROOT/'data/211_collector';RAW.mkdir(parents=True,exist_ok=True)

def month_jobs(first,last):
    current=date.fromisoformat(first+'-01');finish=date.fromisoformat(last+'-01')
    if current>finish:raise ValueError('Start month follows end month')
    while current<=finish:
        end=date(current.year,current.month,calendar.monthrange(current.year,current.month)[1])
        yield current,end
        current=date(current.year+(current.month==12),1 if current.month==12 else current.month+1,1)

def validate(result,start,end,config):
    if result['period_start']!=start.isoformat() or result['period_end']!=end.isoformat():raise ValueError('Wrong report dates; dashboard may not have applied new filters')
    if result['geography_label']!=config['geography_label']:raise ValueError('Wrong report geography')
    if result['display_mode']!=config['display_mode']:raise ValueError('Wrong report count/percent mode')
    if not result['count_reconciliation_passed']:raise ValueError('Exact counts did not reconcile')

def challenge(page,response=None):
    text=page.locator('body').inner_text(timeout=10000)[:5000].lower()
    title=page.title().lower()
    return (response is not None and response.status==403) or any(s in title+' '+text for s in ['just a moment','verify you are human','performing security verification','checking your browser'])

def execute(page,steps,values):
    for step in steps:
        locator=page.locator(step['selector']);action=step['action'];value=str(step.get('value','')).format(**values)
        if action=='click':locator.click()
        elif action=='fill':locator.fill(value)
        elif action=='select':locator.select_option(value)
        elif action=='check':locator.check()
        elif action=='press':locator.press(value)
        elif action=='wait':locator.wait_for(state='visible')
        else:raise ValueError('Unsupported action '+action)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',default=str(ROOT/'211_collector_config.json'));ap.add_argument('--plan',action='store_true');ap.add_argument('--inspect',action='store_true');ap.add_argument('--headed',action='store_true');ap.add_argument('--manual-setup',action='store_true',help='User-operated verification/filter setup in a new visible browser; no automation of challenge');ap.add_argument('--max-months',type=int,default=1)
    args=ap.parse_args();config=json.loads(Path(args.config).read_text(encoding='utf8'))
    if args.manual_setup and not (args.inspect and args.headed):raise SystemExit('--manual-setup requires --inspect --headed, run interactively in your terminal.')
    jobs=[]
    for start,end in month_jobs(config['start_month'],config['end_month']):
        matches=[]
        for f in (OUT/'parsed').glob('*.json'):
            result=json.loads(f.read_text(encoding='utf8'))
            try:validate(result,start,end,config);matches.append(str(f))
            except ValueError:pass
        jobs.append({'start':start.isoformat(),'end':end.isoformat(),'status':'complete' if matches else 'pending','extracts':matches})
    (OUT/'collection_plan.json').write_text(json.dumps(jobs,indent=2),encoding='utf8')
    if args.plan:
        print(json.dumps({'total_months':len(jobs),'complete':sum(j['status']=='complete' for j in jobs),'pending':sum(j['status']=='pending' for j in jobs),'live_enabled':config['enabled_for_live_collection']},indent=2));return
    if not args.inspect and (not config['enabled_for_live_collection'] or not config['month_steps'] or not config['export_selector'] or not config['ready_selector']):
        raise SystemExit('Live adapter not verified. Run --plan or --inspect. Configure actual public UI selectors before enabling. No reports requested.')
    log=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel=config.get('browser_channel','chrome'),headless=not args.headed)
        context=browser.new_context(accept_downloads=True);page=context.new_page();page.set_default_timeout(20000)
        try:
            response=page.goto(config['url'],wait_until='domcontentloaded',timeout=45000)
            if args.manual_setup:
                print('A new unsigned-in browser is open. Complete verification yourself if offered, then set the desired geography and Count display. Open the custom-date controls and press Enter here. No account sign-in or export required.',flush=True)
                input()
                response=None
            if challenge(page,response):raise RuntimeError('Browser verification blocks access. Stopped without bypassing challenge.')
            if args.inspect:
                (OUT/'public_dashboard.html').write_text(page.content(),encoding='utf8')
                controls=page.locator('input,select,button,a,img').evaluate_all('(els)=>els.map(e=>({tag:e.tagName,id:e.id,name:e.name,type:e.type,title:e.title,ariaLabel:e.getAttribute("aria-label"),text:e.textContent.slice(0,120),src:e.tagName==="IMG"?e.getAttribute("src"):null}))')
                (OUT/'public_controls.json').write_text(json.dumps(controls,indent=2),encoding='utf8');print('Saved public UI controls for adapter configuration.');return
            execute(page,config['setup_steps'],{})
            pending=[j for j in jobs if j['status']=='pending'][:args.max_months]
            if args.max_months<1:raise ValueError('--max-months must be positive')
            for job in pending:
                start=date.fromisoformat(job['start']);end=date.fromisoformat(job['end'])
                values={'start_iso':start.isoformat(),'end_iso':end.isoformat(),'start_us':start.strftime('%m/%d/%Y'),'end_us':end.strftime('%m/%d/%Y'),'start_label':start.strftime('%b %d, %Y'),'end_label':end.strftime('%b %d, %Y')}
                execute(page,config['month_steps'],values);page.locator(config['ready_selector']).wait_for(state='visible')
                if challenge(page):raise RuntimeError('Verification encountered during collection; stopped.')
                with page.expect_download(timeout=60000) as downloaded:page.locator(config['export_selector']).click()
                temporary=RAW/f'pending_{start.isoformat()}.pdf';downloaded.value.save_as(str(temporary))
                result=parse(temporary)
                try:validate(result,start,end,config)
                except ValueError:
                    quarantine=RAW/'quarantine';quarantine.mkdir(exist_ok=True);shutil.move(str(temporary),str(quarantine/f'{start.isoformat()}_{int(time.time())}.pdf'));raise
                target,result=archive_import(temporary);temporary.unlink()
                log.append({'start':start.isoformat(),'status':'complete','extract':str(target),'sha256':result['sha256']})
                print(json.dumps(log[-1]),flush=True);time.sleep(config.get('request_pause_seconds',3))
        except Exception as exc:
            log.append({'status':'blocked_or_failed','reason':str(exc)})
            page.screenshot(path=str(OUT/'last_public_page.png'))
            raise
        finally:
            (OUT/'last_run.json').write_text(json.dumps(log,indent=2),encoding='utf8');browser.close()

if __name__=='__main__':main()
