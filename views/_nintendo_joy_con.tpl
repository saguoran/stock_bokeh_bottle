<pre id="pad">Press any button on the Joy-Con...</pre>
<script>
const out = document.getElementById("pad");

window.addEventListener("gamepadconnected", (e) => {
  const g = e.gamepad;
  console.log(`connected: [${g.index}] ${g.id}`, g.mapping || "(no standard mapping)");
});

</script>