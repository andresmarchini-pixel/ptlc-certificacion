"""Genera el sitio estático del Seguimiento de Certificación PTLC Pinamar.

Lee los CSV de data/ y escribe _site/index.html con gráficos Plotly.
Uso:  python build.py            (salida en _site/)
"""
from __future__ import annotations

import html
import os
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "_site"
TZ_AR = timezone(timedelta(hours=-3))
HOY = datetime.now(TZ_AR).date()

AZUL, VERDE, NARANJA, GRIS, ROJO = "#1f5f99", "#2e8b57", "#d9822b", "#9aa5b1", "#c0392b"


# ---------- utilidades ----------
def leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{nombre}.csv", dtype=str, keep_default_na=False)


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.replace("", None), errors="coerce")


def pesos(v, dec: int = 2) -> str:
    if v is None or pd.isna(v):
        return "—"
    txt = f"{float(v):,.{dec}f}"
    return "$" + txt.replace(",", "X").replace(".", ",").replace("X", ".")


def millones(v) -> str:
    if v is None or pd.isna(v):
        return "—"
    return pesos(float(v) / 1e6, 1) + " M"


def pct(v, dec: int = 1) -> str:
    if v is None or pd.isna(v):
        return "—"
    return f"{float(v) * 100:.{dec}f} %".replace(".", ",")


def fecha(s: str) -> str:
    try:
        return datetime.strptime(s, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return s or "—"


def e(x) -> str:
    return html.escape("" if x is None else str(x))


def tabla(df: pd.DataFrame, cols: dict[str, str], fmt: dict | None = None, clase_fila=None) -> str:
    fmt = fmt or {}
    th = "".join(f"<th>{e(t)}</th>" for t in cols.values())
    filas = []
    for _, r in df.iterrows():
        tds = []
        for c in cols:
            v = r[c]
            f = fmt.get(c)
            celda = f(v) if f else e(v)
            al = ' class="n"' if f in (pesos, millones, pct) else ""
            tds.append(f"<td{al}>{celda}</td>")
        cl = f' class="{clase_fila(r)}"' if clase_fila else ""
        filas.append(f"<tr{cl}>{''.join(tds)}</tr>")
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'


def fig_html(fig: go.Figure, primera: list[bool]) -> str:
    fig.update_layout(
        template="plotly_white", margin=dict(l=10, r=10, t=40, b=10), height=380,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12),
        legend=dict(orientation="h", y=-0.15), separators=",.",
    )
    incluir = (True if os.environ.get("PLOTLY_JS") == "inline" else "cdn") if primera[0] else False
    primera[0] = False
    return fig.to_html(full_html=False, include_plotlyjs=incluir, config={"displaylogo": False, "responsive": True})


def kpi(titulo: str, valor: str, nota: str = "") -> str:
    return f'<div class="kpi"><div class="kt">{e(titulo)}</div><div class="kv">{e(valor)}</div><div class="kn">{e(nota)}</div></div>'


# ---------- datos ----------
exp = leer("expedientes")
contrato = leer("contrato")
tram = leer("tramites")
check = leer("checklist")
mensual = leer("mensual")
cap = leer("capitulos")
prox = leer("proximo").iloc[0]
cpr = leer("cert_propuesto_resumen").iloc[0]
cp = leer("cert_propuesto")
cpo = leer("cert_propuesto_obs")
mo4 = leer("mo4_obs")
piping = leer("piping")
rend = leer("rendiciones")

for c in ("monto_certificado", "monto_transferido"):
    exp[c] = num(exp[c])
# días: pagado = transferencia − expediente; pendiente = días hasta hoy (se recalcula en cada build)
fx = pd.to_datetime(exp["fecha_expediente"], errors="coerce")
ft = pd.to_datetime(exp["fecha_transferencia"], errors="coerce")
exp["dias"] = (ft - fx).dt.days
pend = exp["estado"].str.startswith("Pendiente")
exp.loc[pend, "dias"] = (pd.Timestamp(HOY) - fx[pend]).dt.days
exp["dias"] = exp["dias"].astype("Int64")

contrato["monto"] = num(contrato["monto"])
for c in ("cert_basico", "cert_vigente", "real_acum", "plan_acum"):
    mensual[c] = num(mensual[c])
for c in ("contrato", "certificado", "falta", "avance"):
    cap[c] = num(cap[c])
rend["acreditado"] = num(rend["acreditado"])
rend["facturado"] = num(rend["facturado"])
for c in ("importe_basico", "importe_vigente", "avance_anterior", "avance_final"):
    cp[c] = num(cp[c])
for c in ("orden_compra", "acopio", "montaje", "aprobacion", "falta", "avance"):
    piping[c] = num(piping[c])

base_vigente = contrato.loc[contrato["hito"].str.startswith("MO-3"), "monto"].iloc[0]
real = mensual.dropna(subset=["real_acum"])
ult = real.iloc[-1]
plan_ult = ult["plan_acum"]
pend_total = exp.loc[pend, "monto_certificado"].sum()
transferido_total = exp["monto_transferido"].sum()
atrasados = exp[pend & (exp["dias"] > 60)]

# ---------- gráficos ----------
P = [True]
g = []

f1 = go.Figure()
f1.add_bar(x=mensual["fecha"], y=mensual["cert_basico"] / 1e6, name="Certificado del mes (básico, $ M)", marker_color=GRIS, yaxis="y2",
           hovertemplate="%{x|%b %Y}<br>$%{y:,.1f} M<extra></extra>")
f1.add_scatter(x=mensual["fecha"], y=mensual["plan_acum"], name="Plan acumulado", line=dict(color=NARANJA, dash="dash"),
               hovertemplate="%{x|%b %Y}<br>Plan %{y:.1%}<extra></extra>")
f1.add_scatter(x=real["fecha"], y=real["real_acum"], name="Real acumulado", line=dict(color=AZUL, width=3),
               hovertemplate="%{x|%b %Y}<br>Real %{y:.1%}<extra></extra>")
f1.update_layout(title="Curva de avance: real vs. plan (sobre monto con MO-3)",
                 yaxis=dict(tickformat=".0%", range=[0, 1.02]),
                 yaxis2=dict(overlaying="y", side="right", showgrid=False, title="$ M por mes", tickformat=",.0f"))
g_curva = fig_html(f1, P)

c2 = cap.sort_values("avance")
f2 = go.Figure(go.Bar(y=c2["item"] + " · " + c2["nombre"], x=c2["avance"], orientation="h", marker_color=AZUL,
                      customdata=c2[["contrato", "falta"]], text=[pct(v, 0) for v in c2["avance"]], textposition="outside",
                      hovertemplate="%{y}<br>Avance %{x:.1%}<br>Contrato $%{customdata[0]:,.0f}<br>Falta $%{customdata[1]:,.0f}<extra></extra>"))
f2.update_layout(title="Avance por capítulo (Cert. N°17)", xaxis=dict(tickformat=".0%", range=[0, 1.15]), height=620)
g_cap = fig_html(f2, P)

ea = exp[exp["tipo"] == "Avance"]
f3 = go.Figure(go.Bar(x=ea["nombre"], y=ea["dias"],
                      marker_color=[ROJO if (p and d > 60) else (NARANJA if p else VERDE) for p, d in zip(ea["estado"].str.startswith("Pendiente"), ea["dias"])],
                      hovertemplate="%{x}<br>%{y} días<extra></extra>"))
f3.add_hline(y=60, line_dash="dot", line_color=GRIS, annotation_text="60 días")
f3.update_layout(title="Días desde el expediente hasta el pago (verde pagado · naranja pendiente · rojo >60 días)")
g_dias = fig_html(f3, P)

cb = contrato[contrato["base"] == "basico"]
ca = contrato[contrato["base"] == "adecuado"]
f4 = go.Figure()
f4.add_scatter(x=cb["fecha"], y=cb["monto"] / 1e6, mode="lines+markers", line_shape="hv", name="Monto básico (con MO)", line=dict(color=AZUL),
               text=cb["hito"], hovertemplate="%{text}<br>$%{y:,.1f} M<extra></extra>")
f4.add_scatter(x=ca["fecha"], y=ca["monto"] / 1e6, mode="lines+markers", line_shape="hv", name="Monto con adecuaciones provisorias", line=dict(color=NARANJA),
               text=ca["hito"], hovertemplate="%{text}<br>$%{y:,.1f} M<extra></extra>")
f4.update_layout(title="Evolución del monto del contrato ($ M)", yaxis=dict(tickformat=",.0f"))
g_contrato = fig_html(f4, P)

rm = rend.groupby("mes", as_index=False)["acreditado"].sum()
f5 = go.Figure(go.Bar(x=rm["mes"], y=rm["acreditado"] / 1e6, marker_color=VERDE, hovertemplate="%{x}<br>$%{y:,.1f} M<extra></extra>"))
f5.update_layout(title="Acreditaciones de Nación por mes ($ M, extractos bancarios)", yaxis=dict(tickformat=",.0f"))
g_rend = fig_html(f5, P)

# ---------- página ----------
estado_cls = lambda r: "alerta" if str(r.get("estado", "")).startswith("Pendiente") else ""
nivel_cls = lambda r: {"alta": "alerta", "media": "aviso"}.get(r["nivel"], "")
venc = tram[tram["vence"] != ""].copy()
venc["dias_restantes"] = (pd.to_datetime(venc["vence"]) - pd.Timestamp(HOY)).dt.days

kpis = "".join([
    kpi("Monto vigente (básico, con MO-3)", millones(base_vigente), "MO-4 presentada, sin aprobar Nación"),
    kpi("Avance real acumulado", pct(ult["real_acum"]), f"Plan al mismo mes: {pct(plan_ult)}"),
    kpi("Transferido por Nación", millones(transferido_total), "Certificados y AP pagados"),
    kpi("Pendiente de pago", millones(pend_total), f"{int(pend.sum())} expedientes · {len(atrasados)} con más de 60 días"),
    kpi("Próximo certificado", prox["certificado"], f"Período {prox['periodo']} · TAD estimado {fecha(prox['tad_estimado'])}"),
])

alertas = ""
if len(atrasados):
    items = "".join(f"<li>{e(r['nombre'])}: {int(r['dias'])} días sin pago ({pesos(r['monto_certificado'])})</li>" for _, r in atrasados.iterrows())
    alertas += f'<div class="caja alerta"><b>Certificados con más de 60 días sin pago</b><ul>{items}</ul></div>'
pv = venc[(venc["dias_restantes"] >= 0) & (venc["dias_restantes"] <= 10)]
if len(pv):
    items = "".join(f"<li>{e(r['tramite'])}: vence el {fecha(r['vence'])} ({r['dias_restantes']} días)</li>" for _, r in pv.iterrows())
    alertas += f'<div class="caja aviso"><b>Rendiciones que vencen en los próximos 10 días</b><ul>{items}</ul></div>'

rend_pub = rend.drop(columns=["extracto_link"], errors="ignore")

secciones = f"""
<section id="avance"><h2>Avance de obra</h2>
<div class="card">{g_curva}</div>
<div class="card">{g_cap}</div>
<div class="card"><h3>Detalle por capítulo</h3>{tabla(cap, {"item":"Cap.","nombre":"Capítulo","contrato":"Contrato","certificado":"Certificado","falta":"Falta","avance":"Avance"}, {"contrato":millones,"certificado":millones,"falta":millones,"avance":pct})}</div>
</section>

<section id="certificados"><h2>Certificados y transferencias</h2>
<div class="card">{g_dias}</div>
<div class="card">{tabla(exp, {"nombre":"Certificado","tipo":"Tipo","expediente":"Expediente TAD","fecha_expediente":"Fecha exp.","monto_certificado":"Monto","monto_transferido":"Transferido","fecha_transferencia":"Fecha transf.","dias":"Días","estado":"Estado"}, {"monto_certificado":pesos,"monto_transferido":pesos,"fecha_expediente":fecha,"fecha_transferencia":fecha}, estado_cls)}</div>
</section>

<section id="contrato"><h2>Contrato y modificaciones</h2>
<div class="card">{g_contrato}</div>
<div class="card">{tabla(contrato, {"hito":"Hito","fecha":"Fecha","base":"Base","monto":"Monto","fuente":"Fuente"}, {"monto":pesos,"fecha":fecha})}</div>
<div class="card"><h3>Rendiciones, adecuaciones provisorias y modificaciones de obra</h3>{tabla(tram, {"tramite":"Trámite","tipo":"Tipo","expediente":"Expediente","fecha":"Fecha","estado":"Estado","vence":"Vence","detalle":"Detalle"}, {"fecha":fecha,"vence":fecha})}</div>
</section>

<section id="nacion"><h2>Acreditaciones de Nación</h2>
<div class="card">{g_rend}</div>
<div class="card">{tabla(rend_pub, {"rendicion":"Rend.","fecha":"Fecha","concepto":"Concepto","acreditado":"Acreditado","factura":"Factura","facturado":"Facturado","extracto":"Extracto"}, {"acreditado":pesos,"facturado":pesos,"fecha":fecha})}</div>
</section>

<section id="interna"><h2>Documentación interna de la Inspección</h2>
<p class="nota">Borradores y controles de trabajo: no son documentos aprobados.</p>
<div class="card"><h3>Certificado propuesto: {e(cpr['certificado'])} ({e(cpr['periodo'])}) · {e(cpr['estado'])}</h3>
<div class="kpis">{kpi("Importe básico", pesos(num(pd.Series([cpr['importe_basico']]))[0]))}{kpi("Importe vigente", pesos(num(pd.Series([cpr['importe_vigente']]))[0]))}{kpi("Avance del mes", pct(num(pd.Series([cpr['avance_mes']]))[0], 2))}{kpi("Avance acumulado", pct(num(pd.Series([cpr['avance_acumulado']]))[0], 2))}</div>
<p class="nota">Versión: {e(cpr['version'])} · archivo {e(cpr['archivo'])}</p>
{tabla(cp, {"item":"Ítem","descripcion":"Descripción","unidad":"Un.","cantidad":"Cantidad","importe_basico":"Básico","importe_vigente":"Vigente","avance_anterior":"Anterior","avance_final":"Final","respaldo":"Respaldo"}, {"importe_basico":pesos,"importe_vigente":pesos,"avance_anterior":pct,"avance_final":pct})}
<h3>Observaciones</h3>{tabla(cpo, {"nivel":"Nivel","texto":"Observación"}, None, nivel_cls)}</div>
<div class="card"><h3>Documentación del {e(prox['certificado'])}</h3>{tabla(check, {"etapa":"Etapa","documento":"Documento","responsable":"Responsable","firmas":"Firmas","plazo":"Plazo","estado":"Estado","evidencia":"Evidencia"}, {"plazo":fecha})}</div>
<div class="card"><h3>MO-4: observaciones del paquete elevado</h3>{tabla(mo4, {"n":"N°","documento":"Documento","ubicacion":"Ubicación","observacion":"Observación","correccion":"Corrección","estado":"Estado"})}</div>
<div class="card"><h3>Piping por línea e hito (Cert. N°17)</h3>{tabla(piping, {"item":"Ítem","linea":"Línea","avance":"Avance","orden_compra":"OC","acopio":"Acopio","montaje":"Montaje","aprobacion":"Aprobación","falta":"Falta","observacion":"Obs."}, {"avance":pct,"orden_compra":millones,"acopio":millones,"montaje":millones,"aprobacion":millones,"falta":millones})}</div>
</section>
"""

pagina = f"""<!DOCTYPE html>
<html lang="es-AR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Seguimiento Certificación PTLC Pinamar</title>
<style>
body{{margin:0;font-family:Inter,Segoe UI,system-ui,sans-serif;background:#f4f6f8;color:#1d2733}}
header{{background:#14385c;color:#fff;padding:20px 24px}} header h1{{margin:0;font-size:22px}}
header p{{margin:6px 0 0;opacity:.85;font-size:13px}}
nav{{position:sticky;top:0;background:#fff;border-bottom:1px solid #dde3ea;padding:8px 24px;z-index:5;overflow-x:auto;white-space:nowrap}}
nav a{{margin-right:18px;color:#1f5f99;text-decoration:none;font-size:14px}}
main{{max-width:1280px;margin:0 auto;padding:16px}}
h2{{margin:28px 4px 10px;font-size:19px}} h3{{margin:4px 0 10px;font-size:15px}}
.card{{background:#fff;border:1px solid #dde3ea;border-radius:10px;padding:14px;margin-bottom:14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:14px}}
.kpi{{background:#fff;border:1px solid #dde3ea;border-radius:10px;padding:12px}}
.kt{{font-size:12px;color:#5b6b7b}} .kv{{font-size:22px;font-weight:600;margin:4px 0}} .kn{{font-size:12px;color:#5b6b7b}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:12.5px}}
th{{background:#eef2f6;text-align:left;padding:6px 8px;position:sticky;top:0}} td{{padding:6px 8px;border-top:1px solid #eef1f4;vertical-align:top}}
td.n{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}
tr.alerta td{{background:#fdf0ef}} tr.aviso td{{background:#fff7e8}}
.caja{{border-radius:10px;padding:10px 14px;margin-bottom:12px;font-size:14px}} .caja ul{{margin:6px 0 0 18px;padding:0}}
.caja.alerta{{background:#fdf0ef;border:1px solid #f1c4bf}} .caja.aviso{{background:#fff7e8;border:1px solid #f3dcae}}
.nota{{font-size:12px;color:#5b6b7b}} footer{{text-align:center;font-size:12px;color:#5b6b7b;padding:24px}}
</style></head><body>
<header><h1>Seguimiento de Certificación · PTLC Pinamar</h1>
<p>Planta de Tratamiento de Líquidos Cloacales · Inspección CALP · Última revisión de correo y Drive: {fecha(prox['ultima_revision'])} · Sitio generado: {datetime.now(TZ_AR):%d/%m/%Y %H:%M}</p><p><a href="reportes/" style="color:#7dd3fc">Reportes de obra (PDF) →</a></p>
</header>
<nav><a href="#avance">Avance</a><a href="#certificados">Certificados</a><a href="#contrato">Contrato</a><a href="#nacion">Nación</a><a href="#interna">Doc. interna</a></nav>
<main>
<div class="kpis">{kpis}</div>
{alertas}
{secciones}
</main>
<footer>Datos: carpeta <code>data/</code> del repositorio (CSV). Fuentes: expedientes TAD, planillas de rendición, certificados de avance y correos de la Municipalidad.</footer>
</body></html>"""

OUT.mkdir(exist_ok=True)
(OUT / "index.html").write_text(pagina, encoding="utf-8")
# Copia los CSV para que se puedan descargar desde el sitio (sin los enlaces a Drive).
(OUT / "data").mkdir(exist_ok=True)
for p in DATA.glob("*.csv"):
    df = pd.read_csv(p, dtype=str, keep_default_na=False)
    df.drop(columns=[c for c in ("extracto_link",) if c in df.columns]).to_csv(OUT / "data" / p.name, index=False)
print(f"OK: {OUT / 'index.html'}")
