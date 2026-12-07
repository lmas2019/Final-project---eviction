/* Public 211 dashboard only. Three-report trial; no external uploads. */
(() => {
  "use strict";
  if (location.origin !== "https://ct.211counts.org") throw new Error("Run on https://ct.211counts.org/");
  const panelId = "eviction-pilot-211-helper";
  const previous = document.getElementById(panelId);
  if (previous) throw new Error("Close the previous helper panel before pasting this helper.");
  const key = "eviction-pilot-211-zip06716-trial-v1";
  const months = ["2026-06", "2026-07", "2026-08"];
  const labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const fresh = () => ({version:1, zip:"06716", internalId:"6741", jobs:months.map(month => ({month, state:"pending"}))});
  let state;
  try {
    const saved = localStorage.getItem(key);
    state = saved ? JSON.parse(saved) : fresh();
    if (state.version !== 1 || state.zip !== "06716" || state.internalId !== "6741" ||
        state.jobs.length !== 3 || state.jobs.some((j,i) => j.month !== months[i] ||
          !["pending","awaiting_confirmation","saved_unvalidated"].includes(j.state))) throw new Error("Unexpected saved queue");
    localStorage.setItem(key, JSON.stringify(state));
  } catch (e) { throw new Error(`Cannot safely load/save progress: ${e.message}. No requests sent.`); }
  const persist = () => localStorage.setItem(key, JSON.stringify(state));
  const panel = document.createElement("section"); panel.id = panelId;
  Object.assign(panel.style,{position:"fixed",bottom:"16px",right:"16px",zIndex:"2147483647",background:"white",color:"#111",border:"2px solid #17646b",padding:"16px",maxWidth:"400px",font:"14px/1.5 sans-serif"});
  const title = document.createElement("strong"); title.textContent = "211 trial: ZIP 06716, Jun-Aug 2026";
  const status = document.createElement("p");
  const progress = document.createElement("p");
  const start = document.createElement("button"); start.textContent = "Start / resume";
  const confirm = document.createElement("button"); confirm.textContent = "File is in Downloads - continue";
  const retry = document.createElement("button"); retry.textContent = "File missing - request it again";
  const exportButton = document.createElement("button"); exportButton.textContent = "Save progress manifest";
  const close = document.createElement("button"); close.textContent = "Close";
  let busy = false, closed = false, controller;
  const waiting = () => state.jobs.find(j => j.state === "awaiting_confirmation");
  const render = message => {
    if (message) status.textContent = message;
    progress.textContent = state.jobs.map(j => `${j.month}: ${j.state}`).join(" | ");
    start.disabled = busy || Boolean(waiting()) || state.jobs.every(j => j.state === "saved_unvalidated");
    confirm.disabled = busy || !waiting(); retry.disabled = busy || !waiting();
  };
  const saveBlob = (blob,name) => {
    const url=URL.createObjectURL(blob), a=document.createElement("a");
    a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
    setTimeout(() => URL.revokeObjectURL(url),60000);
  };
  const runNext = async () => {
    if (busy || closed || waiting()) return;
    const job = state.jobs.find(j => j.state === "pending");
    if (!job) { render("Trial files confirmed saved. PDF contents still need validation. Save the manifest and share the three PDFs."); return; }
    busy=true; render(`Waiting 5 seconds before ${job.month}. Close cancels this run.`);
    await new Promise(resolve => setTimeout(resolve,5000));
    if (closed) {busy=false;return;}
    const [year,month]=job.month.split("-").map(Number);
    const last = new Date(Date.UTC(year,month,0)).getUTCDate();
    controller = new AbortController(); const timeout=setTimeout(() => controller.abort(),60000);
    try {
      const body=new URLSearchParams({id:JSON.stringify({ids:[state.internalId]}),timeIntervalId:"0",
        fromDate:`${labels[month-1]} 1, ${year}`,toDate:`${labels[month-1]} ${last}, ${year}`,
        type:"Z",categoryId:"0",centerId:"35",viewAs:"count",sourceType:"",identifierCategory:"",methodOfContacts:"{}"});
      const response=await fetch("/dashBoard/downloadPdf",{method:"POST",credentials:"same-origin",redirect:"error",headers:{"Content-Type":"application/x-www-form-urlencoded;charset=UTF-8"},body,signal:controller.signal});
      if (!response.ok) throw new Error(`HTTP ${response.status}. If verification is needed, complete it using the normal site download, then press Start / resume.`);
      const blob=await response.blob();
      if (await blob.slice(0,5).text() !== "%PDF-") throw new Error("Response was not a PDF. Complete any site verification normally before resuming.");
      const digest=await crypto.subtle.digest("SHA-256",await blob.arrayBuffer());
      job.filename=`211_ZIP06716_${job.month}_count.pdf`;job.bytes=blob.size;
      job.sha256=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,"0")).join("");
      job.receivedAt=new Date().toISOString();job.state="awaiting_confirmation";
      persist(); // Save before triggering download; never assume browser saved it.
      saveBlob(blob,job.filename);
      render(`Check Downloads for ${job.filename}. Confirm only if saved; otherwise choose File missing. This does not validate report content.`);
    } catch(e) {
      render(`Stopped: ${e.message}. No automatic retry. Progress retained where storage is available.`);
    } finally {clearTimeout(timeout);busy=false;controller=null;render();}
  };
  start.onclick=runNext;
  confirm.onclick=() => {
    const job=waiting();if (!job || busy) return;
    job.state="saved_unvalidated";job.userConfirmedSavedAt=new Date().toISOString();
    try {persist();} catch(e) {job.state="awaiting_confirmation";render(`Could not save progress: ${e.message}`);return;}
    runNext();
  };
  retry.onclick=() => {
    const job=waiting();if (!job || busy) return;
    job.state="pending";
    try {persist();} catch(e) {job.state="awaiting_confirmation";render(`Could not save progress: ${e.message}`);return;}
    runNext();
  };
  exportButton.onclick=() => saveBlob(new Blob([JSON.stringify({...state,exportedAt:new Date().toISOString(),note:"Saved status is user-confirmed only; PDF geography, dates and counts are not validated. No cookies or credentials included."},null,2)],{type:"application/json"}),"211_ZIP06716_trial_progress.json");
  close.onclick=() => {closed=true;if(controller)controller.abort();panel.remove();};
  panel.append(title,status,progress,start,confirm,retry,exportButton,close);document.body.append(panel);
  render(waiting() ? `Resume: check Downloads for ${waiting().filename}, then confirm or request again.` : "Three reports only. Each download needs your confirmation before the next. Saved progress stays in this browser on this site.");
})();
