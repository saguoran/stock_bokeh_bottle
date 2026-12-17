const content = document.getElementById("content");
var jump = document.getElementById("jump");
var overlay = document.getElementById("overlay");


let observer = null;
function watchButtons() {
  if (!("IntersectionObserver" in window)) return;
  if (observer) observer.disconnect();
  const el = document.querySelector("footer");
  if (!el) return;
  observer = new IntersectionObserver(([entry]) => {
    jump.hidden = entry.isIntersecting;
    setTimeout(_=>{
      if(jump.hidden){
      jump.style.display = "none";
    }else{
      jump.style.display = "block";
    }}, 300
  )
  });
  observer.observe(el);
}

if(jump){
jump.addEventListener("click", (ev) => {
  ev.preventDefault();
  document.querySelector("footer").scrollIntoView({ behavior: "smooth", block: "end" });
});
}

content?.addEventListener("submit", async (ev) => {
  overlay.removeAttribute("disabled");
  ev.preventDefault();
  const btn = ev.submitter;
  if (!btn || btn.disabled) return;

  btn.disabled = true;
  try {
    const res = await fetch("/recicle", {
      method: "POST",
      headers: { "X-Requested-With": "fetch" },
      body: new URLSearchParams({ event_id: btn.value }),
    });
    if (res.status === 401) { location.href = "/login?expired=1"; return; }
    if (!res.ok) throw new Error(res.status);

    content.innerHTML = await res.text();
    watchButtons();                                  // watch the new #buttons
    document.getElementById("buttons").scrollIntoView({ behavior: "instant", block: "end" });
  } catch (err) {
    btn.disabled = false;
    alert(content.dataset.saveFailed);
  } finally {
    overlay.setAttribute("disabled", "");
  }
});
watchButtons();