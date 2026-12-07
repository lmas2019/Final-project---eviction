/* Run only on the public Connecticut 211 Counts dashboard. No external uploads. */
(() => {
  "use strict";
  if (location.origin !== "https://ct.211counts.org") {
    throw new Error("Open https://ct.211counts.org/ before running this helper.");
  }
  if (document.getElementById("eviction-pilot-211-helper")) {
    throw new Error("Helper already installed. Refresh the page to reset it.");
  }
  const panel = document.createElement("section");
  panel.id = "eviction-pilot-211-helper";
  Object.assign(panel.style, {position:"fixed", bottom:"16px", right:"16px", zIndex:"2147483647",
    background:"white", color:"#111", border:"2px solid #17646b", padding:"16px",
    maxWidth:"360px", font:"14px/1.5 sans-serif", boxShadow:"0 3px 18px #777"});
  const title = document.createElement("strong");
  title.textContent = "211 collection: single-report test";
  const status = document.createElement("p");
  status.textContent = "Ready: ZIP 06716, September 1?30, 2026, counts. Only one report will be requested.";
  const button = document.createElement("button");
  button.textContent = "Download test report";
  const close = document.createElement("button");
  close.textContent = "Close";
  close.style.marginLeft = "8px";
  close.onclick = () => panel.remove();
  panel.append(title, status, button, close);
  document.body.append(panel);
  button.onclick = async () => {
    button.disabled = true;
    status.textContent = "Requesting report?";
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 60000);
    try {
      const body = new URLSearchParams({
        id: JSON.stringify({ids:["6741"]}), timeIntervalId:"0",
        fromDate:"Sep 1, 2026", toDate:"Sep 30, 2026", type:"Z",
        categoryId:"0", centerId:"35", viewAs:"count", sourceType:"",
        identifierCategory:"", methodOfContacts:"{}"
      });
      const response = await fetch("/dashBoard/downloadPdf", {
        method:"POST", credentials:"same-origin", redirect:"error",
        headers:{"Content-Type":"application/x-www-form-urlencoded;charset=UTF-8"},
        body, signal:controller.signal
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}; no retry was attempted.`);
      const blob = await response.blob();
      const signature = await blob.slice(0,5).text();
      if (signature !== "%PDF-") throw new Error("Response was not a PDF. No file was saved.");
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "211_ZIP06716_2026-09_count_TEST.pdf";
      document.body.append(anchor); anchor.click(); anchor.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = `PDF received (${blob.size.toLocaleString()} bytes); download requested. Check Downloads. Content is NOT yet validated: confirm ZIP 06716, Sept 1?30 2026, total 92, housing 12, rent assistance 2. Send the PDF for verification before batch collection.`;
      button.textContent = "Test completed";
    } catch (error) {
      status.textContent = `Stopped: ${error.message}. No automatic retry. Share this message, without cookies or tokens.`;
      button.textContent = "Test stopped";
    } finally {
      clearTimeout(timeout);
    }
  };
})();
