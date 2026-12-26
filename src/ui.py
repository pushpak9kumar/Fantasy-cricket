"""HTML, CSS and JavaScript for the app's header and team view."""
from html import escape

CSS = """<style>
body{margin:0;font-family:'Segoe UI',sans-serif;color:#fff}
.hero{background:linear-gradient(120deg,#1a2233,#7a1f3d);border-radius:16px;padding:22px}
.hero h1{margin:0;color:#d4af37}
.total{font-size:42px;font-weight:700}
.pitch{background:repeating-linear-gradient(#1f6b3a 0 40px,#23773f 40px 80px);
  border-radius:16px;padding:14px;margin-top:14px}
.row{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:10px 0}
.card{background:#fff;color:#111;border-radius:12px;padding:8px;width:128px;text-align:center;
  border-top:6px solid;transition:transform .2s;animation:rise .5s ease both}
.card:hover{transform:translateY(-6px) scale(1.04)}
.England{border-color:#c8102e}.South{border-color:#007a4d}
.badge{background:#d4af37;border-radius:8px;padding:0 6px;font-weight:700}
.label{text-align:center;font-weight:700;letter-spacing:2px}
small{color:#555}
@keyframes rise{from{opacity:0;transform:translateY(15px)}}
</style>"""

SCRIPT = """<script>
const el = document.querySelector('.total');
const goal = Number(el.dataset.goal);
let start = null;
function step(time) {
  start = start || time;
  const share = Math.min((time - start) / 900, 1);
  el.textContent = Math.round(goal * share);
  if (share < 1) requestAnimationFrame(step);
}
requestAnimationFrame(step);
</script>"""


def card(p, team):
    badge = ""
    if p["name"] == team["captain"]["name"]:
        badge = " <span class='badge'>C</span>"
    elif p["name"] == team["vice"]["name"]:
        badge = " <span class='badge'>VC</span>"
    return (f"<div class='card {p['team'].split()[0]}'><b>{escape(p['name'])}</b>{badge}<br>"
            f"<small>{p['category']} · {p['mu']:.0f} pts · {p['p']:.0%}</small></div>")


def team_page(team, expected):
    rows = ""
    for category in ("WK", "BAT", "AR", "BOWL"):
        cards = "".join(card(p, team) for p in team["xi"] if p["category"] == category)
        rows += f"<div class='row'>{cards}</div>"
    bench = "".join(card(p, team) for p in team["bench"])
    return (f"{CSS}<div class='hero'><h1>TESTAMENT</h1>South Africa v England · Newlands"
            f"<div class='total' data-goal='{expected:.0f}'>0</div>expected points</div>"
            f"<div class='pitch'>{rows}</div>"
            f"<div class='pitch'><div class='label'>BENCH</div><div class='row'>{bench}</div></div>"
            f"{SCRIPT}")