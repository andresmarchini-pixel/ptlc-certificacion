"""Página de reportes de obra (PDF) del sitio PTLC Pinamar.

Copia los PDF de reportes/ a _site/reportes/ y genera _site/reportes/index.html.
Lo ejecuta el workflow después de build.py. Sin dependencias externas.
"""
import html
import os
import shutil
from pathlib import Path

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, "_site", "reportes")
OUT = os.path.join(DIR, "index.html")

def ar(x, dec=2):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def m(x):
    return f"$ {ar(x/1_000_000, 0)} M"

# n, mes, avance del mes %, avance acumulado %, monto acumulado $, archivo
certs = [
 (1,"Jul 2025",0.01,0.01,2266552.80,"PTLC_Reporte_Mensual_2025-07_Cert1.pdf"),
 (2,"Ago 2025",0.06,0.07,13421559.80,"PTLC_Reporte_Mensual_2025-08_Cert2.pdf"),
 (3,"Sep 2025",0.18,0.25,46873342.32,"PTLC_Reporte_Mensual_2025-09_Cert3.pdf"),
 (4,"Oct 2025",2.05,2.30,430209913.40,"PTLC_Reporte_Mensual_2025-10_Cert4.pdf"),
 (5,"Nov 2025",3.17,5.47,1025042262.10,"PTLC_Reporte_Mensual_2025-11_Cert5.pdf"),
 (6,"Dic 2025",6.38,11.85,2221326345.95,"PTLC_Reporte_Mensual_2025-12_Cert6.pdf"),
 (7,"Ene 2026",2.14,13.99,2621487864.24,"PTLC_Reporte_Mensual_2026-01_Cert7.pdf"),
 (8,"Feb 2026",0.79,14.78,2770121681.91,"PTLC_Reporte_Mensual_2026-02_Cert8.pdf"),
 (9,"Mar 2026",0.70,15.48,2901105956.35,"PTLC_Reporte_Mensual_2026-03_Cert9.pdf"),
 (10,"Abr 2026",0.71,16.19,3034642916.91,"PTLC_Reporte_Mensual_2026-04_Cert10.pdf"),
 (11,"May 2026",10.47,24.50,5299719491.14,"PTLC_Reporte_Mensual_2026-05_Cert11.pdf"),
 (12,"Jun 2026",10.49,35.18,7569437668.02,"PTLC_Reporte_Mensual_2026-06_Cert12.pdf"),
 (13,"Jul 2026",2.84,38.03,8184713922.39,"PTLC_Reporte_Mensual_2026-07_Cert13.pdf"),
 (14,"Ago 2026",4.06,41.90,9063965497.94,"PTLC_Reporte_Mensual_2026-08_Cert14.pdf"),
 (15,"Sep 2026",7.42,49.36,10668269784.47,"PTLC_Reporte_Mensual_2026-09_Cert15.pdf"),
 (16,"Oct 2026",3.70,53.06,11467429320.60,"PTLC_Reporte_Mensual_2026-10_Cert16.pdf"),
]
# Certificado 17: viene en el reporte semanal del 25/12 (nueva base: total provisorio incl. modificaciones)
cert17 = (17,"Nov 2026",6.55,42.93,13530860244.86,"PTLC_Reporte_Semanal_2026-12-25.pdf")

# fecha, día de obra, día de inspección, lluvia mm, archivo
weekly = [
 ("30/10/2026",471,183,28.9,"PTLC_Reporte_Semanal_2026-10-30.pdf"),
 ("06/11/2026",478,190,36.5,"PTLC_Reporte_Semanal_2026-11-06.pdf"),
 ("13/11/2026",485,197,0.4,"PTLC_Reporte_Semanal_2026-11-13.pdf"),
 ("20/11/2026",492,204,59.3,"PTLC_Reporte_Semanal_2026-11-20.pdf"),
 ("27/11/2026",499,211,8.7,"PTLC_Reporte_Semanal_2026-11-27.pdf"),
 ("04/12/2026",506,218,10.1,"PTLC_Reporte_Semanal_2026-12-04.pdf"),
 ("11/12/2026",513,225,70.2,"PTLC_Reporte_Semanal_2026-12-11.pdf"),
 ("18/12/2026",520,232,18.9,"PTLC_Reporte_Semanal_2026-12-18.pdf"),
 ("25/12/2026",527,239,45.2,"PTLC_Reporte_Semanal_2026-12-25.pdf"),
 ("01/01/2027",534,246,6.1,"PTLC_Reporte_Semanal_2027-01-01.pdf"),
]

# ---- gráfico: avance acumulado por certificado (SVG) ----
W, H, PL, PB, PT = 960, 330, 52, 46, 24
allc = certs + [cert17]
n = len(allc)
bw = (W - PL - 20) / n
maxv = 60
def y(v): return PT + (H - PT - PB) * (1 - v / maxv)
bars = []
for i, c in enumerate(allc):
    x = PL + i * bw + bw * 0.15
    w = bw * 0.7
    color = "#f59e0b" if c[0] == 17 else "#0ea5a4"
    yy = y(c[3])
    bars.append(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{w:.1f}" height="{(H-PB-yy):.1f}" rx="4" fill="{color}"/>')
    bars.append(f'<text x="{x+w/2:.1f}" y="{yy-6:.1f}" text-anchor="middle" class="lbl">{ar(c[3],2)}%</text>')
    bars.append(f'<text x="{x+w/2:.1f}" y="{H-PB+16}" text-anchor="middle" class="ax">C{c[0]}</text>')
grid = []
for g in [0, 10, 20, 30, 40, 50, 60]:
    gy = y(g)
    grid.append(f'<line x1="{PL}" x2="{W-10}" y1="{gy:.1f}" y2="{gy:.1f}" class="grid"/>')
    grid.append(f'<text x="{PL-8}" y="{gy+4:.1f}" text-anchor="end" class="ax">{g}%</text>')
chart = f'<svg viewBox="0 0 {W} {H}" class="chart" role="img" aria-label="Avance acumulado por certificado">{"".join(grid)}{"".join(bars)}</svg>'

# ---- tablas ----
NOTAS = {
    10: ["14,03 % con la MO-1 (sin ella, 16,19 %)"],
    11: ["Incluye la MO-1"],
    12: ["MO-1 aprobada: plazo al 11/11/2027"],
    13: ["MO-2 en trámite (formalización)"],
    15: ["MO-2 aprobada"],
    16: ["MO-3 aprobada (Decreto 1879/2026)"],
    17: ["Nueva base: total provisorio con modificaciones", "Incluye ítems de hormigón de la MO-3"],
}
MODS = [
    ("MO-1", "Aprobada (junio 2026). Nuevo plazo de ejecución al 11/11/2027.", "Desde el Cert. 10 (14,03 % con la MO-1)"),
    ("MO-2", "Aprobada (septiembre 2026). Aireadores superficiales en lugar de sopladores y difusores.", "Cert. 15: 30 % certificado contra orden de compra de equipos de la MO-2"),
    ("MO-3", "Aprobada. Decreto municipal 1879/2026 (expediente EX-2026-105134175).", "Desde el Cert. 16. Cert. 17: ítems de hormigón agregados"),
    ("MO-4", "Próxima. Equipamiento del módulo 2 (caudal 24.000 m³/día). Documentación en revisión.", "Certificados siguientes"),
]
mod_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in MODS)
mods_card = f"""
  <div class="card">
    <h2>Modificaciones de obra</h2>
    <p class="sub">Estado de cada modificación y en qué certificado impacta.</p>
    <table>
      <thead><tr><th>Modificación</th><th>Estado</th><th>Impacto en certificados</th></tr></thead>
      <tbody>{mod_rows}</tbody>
    </table>
  </div>
"""
cert_rows = []
for c in allc:
    nota = "".join(f'<span class="nota">{t}</span>' for t in NOTAS.get(c[0], []))
    cert_rows.append(
        f'<tr><td>N.º {c[0]}</td><td>{c[1]}</td><td>{ar(c[2])} %</td>'
        f'<td><b>{ar(c[3])} %</b> {nota}</td><td>{m(c[4])}</td>'
        f'<td><a class="pdf" href="{c[5]}" target="_blank" rel="noopener">Ver</a> <a class="pdf sec" href="{c[5]}" download>PDF</a></td></tr>')

week_rows = []
for w in weekly:
    week_rows.append(
        f'<tr><td>{w[0]}</td><td>{w[1]}</td><td>{w[2]}</td><td>{ar(w[3],1)} mm</td>'
        f'<td><a class="pdf" href="{w[4]}" target="_blank" rel="noopener">Ver</a> <a class="pdf sec" href="{w[4]}" download>PDF</a></td></tr>')

# ---- visor de PDF en la misma página ----
opciones = [(f"Certificado {c[0]} · {c[1]}", c[5]) for c in allc] + [(f"Semana al {w[0]}", w[4]) for w in weekly]
ops_html = "".join(
    f'<option value="{f}"{" selected" if f == "PTLC_Reporte_Semanal_2027-01-01.pdf" else ""}>{e_txt}</option>'
    for e_txt, f in opciones)
visor = f"""
  <div class="card visor">
    <h2>Ver reporte</h2>
    <p class="sub">Elegí un certificado o una semana para verlo acá. También podés abrirlo en otra pestaña con «Ver» o bajarlo con «PDF».</p>
    <select id="sel" aria-label="Reporte a mostrar">{ops_html}</select>
    <iframe id="visor" title="Reporte de obra" src="PTLC_Reporte_Semanal_2027-01-01.pdf"></iframe>
    <p class="ayuda">Si el PDF no se muestra en tu celular, usá «Ver» para abrirlo en el navegador.</p>
  </div>
  <script>
    document.getElementById("sel").addEventListener("change", function (ev) {{
      document.getElementById("visor").src = ev.target.value;
    }});
  </script>
"""

page = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PTLC Pinamar · Reportes de obra</title>
<style>
:root {{ --bg:#0b1220; --card:#111b2e; --line:#1f2d45; --txt:#e6edf7; --mut:#8aa0bf; --acc:#0ea5a4; --warn:#f59e0b; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--txt); }}
header {{ padding:28px 32px; background:linear-gradient(135deg,#0f766e,#0b1220 70%); border-bottom:1px solid var(--line); }}
header h1 {{ margin:0 0 6px; font-size:26px; }}
header p {{ margin:0; color:var(--mut); font-size:14px; }}
main {{ padding:24px 32px 48px; max-width:1100px; margin:0 auto; }}
.kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin-bottom:22px; }}
.kpi {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px; }}
.kpi small {{ color:var(--mut); font-size:12px; text-transform:uppercase; letter-spacing:.04em; }}
.kpi b {{ display:block; font-size:26px; margin-top:6px; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; margin-bottom:22px; }}
.card h2 {{ margin:0 0 4px; font-size:18px; }}
.card > p.sub {{ margin:0 0 12px; color:var(--mut); font-size:13px; }}
.chart {{ width:100%; height:auto; }}
.chart .grid {{ stroke:var(--line); stroke-width:1; }}
.chart .ax {{ fill:var(--mut); font-size:11px; }}
.chart .lbl {{ fill:var(--txt); font-size:10.5px; font-weight:600; }}
.legend {{ font-size:12px; color:var(--mut); margin-top:6px; }}
.legend i {{ display:inline-block; width:10px; height:10px; border-radius:3px; margin:0 4px 0 12px; vertical-align:middle; }}
.aviso {{ border-left:4px solid var(--warn); background:#1c1708; padding:14px 16px; border-radius:10px; font-size:14px; line-height:1.5; margin-bottom:22px; }}
table {{ width:100%; border-collapse:collapse; font-size:14px; }}
th, td {{ padding:10px 8px; border-bottom:1px solid var(--line); text-align:left; vertical-align:middle; }}
th {{ color:var(--mut); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.04em; }}
.nota {{ display:block; color:var(--warn); font-size:12px; font-weight:400; margin-top:2px; }}
a.pdf {{ display:inline-block; padding:5px 12px; border-radius:999px; background:var(--acc); color:#04201f; text-decoration:none; font-weight:700; font-size:12px; }}
a.pdf:hover {{ filter:brightness(1.1); }}
a.pdf.sec {{ background:transparent; color:var(--acc); border:1px solid var(--acc); }}
.visor select {{ background:var(--card); color:var(--txt); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:14px; max-width:100%; }}
.visor iframe {{ width:100%; height:640px; border:1px solid var(--line); border-radius:10px; margin-top:12px; background:#fff; }}
.visor .ayuda {{ color:var(--mut); font-size:12px; margin-top:8px; }}
footer {{ color:var(--mut); font-size:12px; text-align:center; padding:20px; }}
</style></head>
<body>
<header>
  <h1>PTLC Pinamar · Reportes de obra</h1>
  <p>Planta de Tratamiento de Líquidos Cloacales · Contratista SABAVISA S.A. · Inspección técnica (Calp) · Licitación Pública N.º 1/2025</p>
  <p><a href="../" style="color:#5eead4">← Volver al seguimiento de certificación</a></p>
</header>
<main>
  <div class="kpis">
    <div class="kpi"><small>Avance acumulado (Cert. 16)</small><b>53,06 %</b></div>
    <div class="kpi"><small>Avance acumulado (Cert. 17)</small><b>42,93 %</b></div>
    <div class="kpi"><small>Monto acumulado Cert. 17</small><b>{m(13530860244.86)}</b></div>
    <div class="kpi"><small>Día de obra</small><b>534</b></div>
  </div>

  {visor}
  <div class="aviso"><b>Por qué baja el porcentaje del Cert. 17.</b> Desde el reporte del 11/12, el avance se calcula sobre el total de obra provisorio, que incluye las modificaciones de obra aprobadas. Por eso el 53,06 % del Certificado 16 y el 42,93 % del Certificado 17 son correctos, pero corresponden a bases distintas. En el reporte del 25/12 el Certificado 16 figura como 36,38 % en esa nueva base.</div>

  <div class="card">
    <h2>Avance físico acumulado por certificado</h2>
    <p class="sub">Certificados 1 al 16 según el reporte mensual. El Certificado 17 (amarillo) usa la nueva base.</p>
    {chart}
    <div class="legend"><i style="background:#0ea5a4"></i>Base original<i style="background:#f59e0b"></i>Certificado 17, nueva base</div>
  </div>

  <div class="card">
    <h2>Certificados</h2>
    <p class="sub">Avance del mes, avance acumulado y monto acumulado, con el PDF del reporte.</p>
    <table>
      <thead><tr><th>Cert.</th><th>Mes</th><th>Avance del mes</th><th>Acumulado</th><th>Monto acumulado</th><th>Reporte</th></tr></thead>
      <tbody>{"".join(cert_rows)}</tbody>
    </table>
  </div>

{mods_card}  <div class="card">
    <h2>Reportes semanales</h2>
    <p class="sub">Semanas del 30/10/2026 al 01/01/2027, con días de obra, días de inspección y lluvia registrada.</p>
    <table>
      <thead><tr><th>Semana (cierre)</th><th>Día de obra</th><th>Día de inspección</th><th>Lluvia</th><th>Reporte</th></tr></thead>
      <tbody>{"".join(week_rows)}</tbody>
    </table>
  </div>
</main>
<footer>Fuente: Inspección técnica (Calp). Montos y avance según Certificados de Avance (Subsecretaría de Recursos Hídricos). Clima: Open-Meteo, coordenadas de Pinamar (modelo, no estación oficial).</footer>
</body></html>
"""

os.makedirs(DIR, exist_ok=True)
for pdf in sorted(Path(ROOT, "reportes").glob("*.pdf")):
    shutil.copy(pdf, os.path.join(DIR, pdf.name))
with open(OUT, "w", encoding="utf-8") as f:
    f.write(page)
print("ok", OUT, len(page))
