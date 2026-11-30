const content = document.getElementById("content");

content.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const btn = ev.submitter;
  if (!btn || btn.disabled) return;

  btn.disabled = true;  // blocks double taps while the request runs
  try {
    const res = await fetch("/recicle", {
      method: "POST",
      headers: { "X-Requested-With": "fetch" },
      body: new URLSearchParams({ event_id: btn.value }),
    });
    if (res.status === 401) { location.href = "/login?expired=1"; return; }
    if (!res.ok) throw new Error(res.status);
    content.innerHTML = await res.text();  // fresh buttons come back enabled
 } catch (err) {
  btn.disabled = false;
  alert(content.dataset.saveFailed);
}
});