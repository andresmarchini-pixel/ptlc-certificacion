# Seguimiento de Certificación · PTLC Pinamar

Sitio público con el estado de certificación de la Planta de Tratamiento de Líquidos Cloacales de Pinamar: avance de obra, certificados y pagos de Nación, monto del contrato y modificaciones de obra, rendiciones de cuentas y la documentación del próximo certificado.

## Cómo funciona

```
Mails de V. Yaryour + Drive ──► tarea programada de Claude ──► data/*.csv ──► push a main
                                                                                   │
                                     GitHub Pages ◄── build.py (pandas + Plotly) ◄─┘  (GitHub Actions)
```

1. La tarea programada revisa los correos y el Drive, actualiza los CSV de `data/` y hace *commit* y *push*.
2. Cada push a `main` dispara `.github/workflows/pages.yml`, que corre `python build.py` y publica `_site/` en GitHub Pages.
3. Además el workflow corre todos los días a las 06:17 (hora argentina) para recalcular los días sin pago aunque no haya datos nuevos.

## Datos (`data/`)

| Archivo | Contenido |
|---|---|
| `expedientes.csv` | Certificados de avance y de adecuación provisoria: expediente TAD, monto, transferencia y estado |
| `contrato.csv` | Evolución del monto del contrato (MO y AP) |
| `tramites.csv` | Rendiciones, pedidos de AP y modificaciones de obra |
| `mensual.csv` | Certificación por mes y curva real vs. plan |
| `capitulos.csv` | Avance por capítulo al último certificado aprobado |
| `rendiciones.csv` | Acreditaciones de Nación según extractos (los enlaces a Drive no se publican) |
| `proximo.csv` | Próximo certificado y fecha de la última revisión |
| `checklist.csv` | Documentación del próximo certificado |
| `cert_propuesto*.csv` | Certificado propuesto del mes y sus observaciones |
| `mo4_obs.csv` | Observaciones del paquete de la MO-4 |
| `piping.csv` | Piping por línea e hito |

Los días de pago se recalculan en cada build: pagado = transferencia − expediente; pendiente = hoy − expediente.

## Probar localmente

```bash
pip install -r requirements.txt
PLOTLY_JS=inline python build.py   # inline: funciona sin internet
# abrir _site/index.html
```

## Puesta en marcha (una sola vez)

En el repo: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
