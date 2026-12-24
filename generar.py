#!/usr/bin/env python3
"""Genera index.html de la hoja del Personaje de Campaña desde datos.json.

RECETA FIJA (aprobada por Brayan el 23/12/2026): el DISEÑO vive en este
script y NO se toca. Las actualizaciones solo editan datos.json (los datos
del personaje y su timeline) y vuelven a correr este generador. Cambiar el
diseño requiere orden expresa de Brayan.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))

CSS = """
  :root{
    --bg:#0d0b08; --panel:#161310; --gold:#c9a227; --gold-light:#e8c55c;
    --text:#f0ece2; --muted:#a89e8a; --line:#5a4a1a; --cell:#100e0a;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  body{background:var(--bg); color:var(--text); font-family:Georgia,'Times New Roman',serif; padding:20px 14px 48px;}
  .sheet{max-width:780px; margin:0 auto; border:3px solid var(--gold); outline:1px solid var(--line); outline-offset:6px; background:var(--panel); padding:28px 22px 30px;}
  h1{text-align:center; font-size:52px; letter-spacing:2px; margin:2px 0 2px;}
  .subtitle{text-align:center; color:var(--gold-light); font-size:18px; margin-bottom:18px;}
  .portrait{display:block; width:280px; max-width:80%; margin:0 auto 20px; border:2px solid var(--gold);}
  .tabs{display:flex; gap:10px; margin:6px 0 22px;}
  .tab{flex:1; text-align:center; padding:12px 6px; border:1px solid var(--gold); color:var(--gold-light); letter-spacing:3px; font-size:15px; text-transform:uppercase; cursor:pointer; background:transparent; font-family:inherit;}
  .tab.active{background:var(--gold); color:#14100a; font-weight:bold;}
  .grid{display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin-bottom:8px;}
  .stat{border:1px solid var(--line); padding:10px 6px; text-align:center; background:var(--cell);}
  .stat .v{font-size:25px; font-weight:bold;}
  .stat .k{font-size:11px; letter-spacing:2px; color:var(--muted); text-transform:uppercase; margin-top:2px;}
  h2{color:var(--gold); font-size:17px; letter-spacing:3px; text-transform:uppercase; border-bottom:1px solid var(--line); padding-bottom:6px; margin:24px 0 12px;}
  .abilities{display:grid; grid-template-columns:repeat(3,1fr); gap:10px;}
  .ability{border:1px solid var(--line); background:var(--cell); text-align:center; padding:10px 4px;}
  .ability .name{font-size:11px; letter-spacing:2px; color:var(--muted); text-transform:uppercase;}
  .ability .score{font-size:24px; font-weight:bold;}
  .ability .mod{color:var(--gold-light); font-size:15px;}
  .twocol{display:grid; grid-template-columns:1fr 1fr; gap:0 28px;}
  ul{list-style:none;}
  li{padding:5px 0; border-bottom:1px dotted #2c2618; font-size:16px;}
  li:last-child{border-bottom:none;}
  li b{color:var(--gold-light); font-weight:normal;}
  .dot{color:var(--gold);}
  table{width:100%; border-collapse:collapse; font-size:15px;}
  th{color:var(--muted); text-align:left; font-size:11px; letter-spacing:2px; text-transform:uppercase; padding:4px 6px; border-bottom:1px solid var(--line);}
  td{padding:6px; border-bottom:1px dotted #2c2618;}
  .persona p{font-size:16px; padding:6px 0; border-bottom:1px dotted #2c2618;}
  .persona p:last-child{border-bottom:none;}
  .persona b{color:var(--gold-light); font-weight:normal;}
  .tl{position:relative; margin:8px 0 0 14px; padding-left:26px; border-left:2px solid var(--line);}
  .event{position:relative; padding:0 0 26px;}
  .event:before{content:""; position:absolute; left:-35px; top:4px; width:14px; height:14px; border-radius:50%; background:var(--gold); border:2px solid #14100a;}
  .event .when{color:var(--gold); font-size:12px; letter-spacing:2px; text-transform:uppercase;}
  .event h3{font-size:20px; margin:3px 0 6px; color:var(--text);}
  .event p{font-size:16px; line-height:1.5; color:var(--text);}
  .event .change{margin-top:6px; font-size:14px; color:var(--gold-light);}
  .footer{text-align:center; color:var(--gold); letter-spacing:2px; font-size:13px; margin-top:28px; text-transform:uppercase;}
  .note{text-align:center; color:var(--muted); font-size:13px; margin-top:10px;}
  @media (max-width:520px){ h1{font-size:40px;} .grid{grid-template-columns:repeat(2,1fr);} .twocol{grid-template-columns:1fr;} }
"""

JS = """
function showSec(name){
  document.getElementById('sec-hoja').style.display = name==='hoja' ? 'block' : 'none';
  document.getElementById('sec-timeline').style.display = name==='timeline' ? 'block' : 'none';
  document.getElementById('tab-hoja').classList.toggle('active', name==='hoja');
  document.getElementById('tab-timeline').classList.toggle('active', name==='timeline');
}
"""

def stat(v, k):
    return f'<div class="stat"><div class="v">{v}</div><div class="k">{k}</div></div>'

def generar(d):
    hab = d["habilidades"]
    mitad = (len(hab) + 1) // 2
    def hab_li(h):
        marca = f' <span class="dot">{h["marca"]}</span>' if h["marca"] else ""
        return f'<li><b>{h["nombre"]}</b> ({h["car"]}) {h["valor"]}{marca}</li>'
    hab_izq = "\n        ".join(hab_li(h) for h in hab[:mitad])
    hab_der = "\n        ".join(hab_li(h) for h in hab[mitad:])

    cars = "\n      ".join(
        f'<div class="ability"><div class="name">{c["nombre"]}</div>'
        f'<div class="score">{c["valor"]}</div>'
        f'<div class="mod">{c["mod"]} · Salv. {c["salvacion"]}'
        + (' <span class="dot">●</span>' if c["competente"] else "") + "</div></div>"
        for c in d["caracteristicas"])

    ataques = "\n      ".join(
        f'<tr><td>{a["arma"]}</td><td>{a["bono"]}</td><td>{a["dano"]}</td><td>{a["notas"]}</td></tr>'
        for a in d["ataques"])

    rasgos = "\n      ".join(f"<li>{r}</li>" for r in d["rasgos"])
    equipo = "\n      ".join(f"<li>{e}</li>" for e in d["equipo"])
    persona = "\n      ".join(
        f'<p><b>{p["clave"]}:</b> {p["texto"]}</p>' for p in d["personalidad"])

    eventos = "\n      ".join(
        f'<div class="event">\n        <div class="when">{e["cuando"]}</div>\n'
        f'        <h3>{e["titulo"]}</h3>\n        <p>{e["texto"]}</p>\n'
        f'        <p class="change">{e["cambio"]}</p>\n      </div>'
        for e in d["timeline"])

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{d['nombre'].title()} — {d['descriptor']} · Roll For It</title>
<style>{CSS}</style>
</head>
<body>
<div class="sheet">
  <h1>{d['nombre']}</h1>
  <div class="subtitle">{d['descriptor']} · {d['clase']} · Nivel {d['nivel']} · {d['especie']} · Trasfondo: {d['trasfondo']}</div>
  <img class="portrait" src="{d['retrato']}" alt="Miniatura de {d['nombre'].title()}, el personaje de campaña">

  <div class="tabs">
    <button class="tab active" id="tab-hoja" onclick="showSec('hoja')">La Hoja</button>
    <button class="tab" id="tab-timeline" onclick="showSec('timeline')">Timeline</button>
  </div>

  <section id="sec-hoja">
    <div class="grid">
      {stat(d['armadura'], 'Clase de armadura')}
      {stat(d['iniciativa'], 'Iniciativa')}
      {stat(d['velocidad'], 'Velocidad (pies)')}
      {stat(f"{d['pg_actuales']} / {d['pg_maximos']}", 'Puntos de golpe')}
      {stat(d['dados_golpe'], 'Dados de golpe')}
      {stat(d['percepcion_pasiva'], 'Percepción pasiva')}
      {stat(d['bono_competencia'], 'Bono de competencia')}
      {stat(d['experiencia'], 'Puntos de experiencia')}
      {stat(d['inspiracion'], 'Inspiración')}
    </div>

    <h2>Características y salvaciones</h2>
    <div class="abilities">
      {cars}
    </div>

    <h2>Habilidades</h2>
    <div class="twocol">
      <ul>
        {hab_izq}
      </ul>
      <ul>
        {hab_der}
      </ul>
    </div>
    <p class="note" style="text-align:left;">● competente · ●● pericia (doble bono)</p>

    <h2>Ataques</h2>
    <table>
      <tr><th>Arma</th><th>Bonificación</th><th>Daño</th><th>Notas</th></tr>
      {ataques}
    </table>

    <h2>Rasgos</h2>
    <ul>
      {rasgos}
    </ul>

    <h2>Equipo y monedas</h2>
    <ul>
      {equipo}
    </ul>

    <h2>Personalidad</h2>
    <div class="persona">
      {persona}
    </div>
  </section>

  <section id="sec-timeline" style="display:none;">
    <div class="tl">
      {eventos}
    </div>
  </section>

  <div class="footer">Roll For It · @RollForItDND</div>
  <div class="note">Hoja viva: se actualiza con cada capítulo de La Cuarta Noche. La historia completa, en el Timeline.</div>
</div>
<script>{JS}</script>
</body>
</html>
"""

if __name__ == "__main__":
    with open(os.path.join(AQUI, "datos.json"), encoding="utf-8") as f:
        datos = json.load(f)
    html = generar(datos)
    destino = os.path.join(AQUI, "index.html")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)
    print("OK", destino, len(html))
