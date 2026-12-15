"""Tablero: ¿pagar hoy, cubrir o esperar?

Para verlo:  streamlit run tablero.py
No descarga ni entrena nada: lee las tablas que guarda el cuaderno.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
st.set_page_config(page_title="El dólar: ¿pagar hoy o esperar?", layout="wide")


@st.cache_data
def cargar():
    cambios = pd.read_csv(CARPETA / "datos_tablero.csv", parse_dates=["fecha"])
    pronostico = pd.read_csv(CARPETA / "pronostico.csv")
    errores = pd.read_csv(CARPETA / "errores_modelos.csv")
    return cambios, pronostico, errores


def numero(x, decimales=1):
    """Escribe un número a la colombiana: 3.507,07"""
    return f"{x:,.{decimales}f}".replace(",", "@").replace(".", ",").replace("@", ".")


def pesos(x):
    """Millones de pesos."""
    return f"${numero(x / 1e6)} M"


cambios, pronostico, errores = cargar()
hoy = pronostico["tasa_hoy"].iloc[0]

# ---------- Opciones de quien decide ----------
st.sidebar.header("Opciones")
factura = st.sidebar.number_input("Factura (USD)", min_value=1_000, value=100_000, step=10_000)
recargo = st.sidebar.slider("Recargo de la cobertura (%)", 0.0, 5.0, 1.89, 0.01) / 100
caja = st.sidebar.slider("Lo que rinde la caja (% anual)", 0.0, 20.0, 5.0, 0.5) / 100
periodo = st.sidebar.selectbox("Historia que se usa", ["Toda la historia", "2020–2022", "2023 en adelante"])

limites = {"Toda la historia": (None, None), "2020–2022": ("2020-01-01", "2022-12-31"),
           "2023 en adelante": ("2023-01-01", None)}
desde, hasta = limites[periodo]
c = cambios.set_index("fecha")["cambio"].loc[desde:hasta]

# ---------- Cuentas ----------
pagar_hoy = factura * hoy
cubrir = pagar_hoy * (1 + recargo)
interes = pagar_hoy * ((1 + caja) ** (91 / 365) - 1)      # lo que gana la plata si no se gasta hoy
extra = pagar_hoy * (c - recargo)                         # esperar menos cubrir

st.title("Factura en dólares: ¿pagar hoy, cubrir o esperar?")
st.caption(f"Para la gerencia financiera. TRM vigente desde el {pronostico['fecha_hoy'].iloc[0]}: ${numero(hoy, 2)}")

a, b, d = st.columns(3)
a.metric("Pagar hoy", pesos(pagar_hoy))
b.metric("Cubrir (se paga en 91 días)", pesos(cubrir))
d.metric("Esperar: entre (9 de cada 10 casos)",
         f"{numero(pagar_hoy * (1 + c.quantile(0.05)) / 1e6, 0)} y {numero(pagar_hoy * (1 + c.quantile(0.95)) / 1e6, 0)} M")

if interes > cubrir - pagar_hoy:
    st.success(f"Sin riesgo cambiario, conviene **cubrir**: la caja gana {pesos(interes)} y el recargo cuesta {pesos(cubrir - pagar_hoy)}.")
else:
    st.success(f"Sin riesgo cambiario, conviene **pagar hoy**: la caja gana {pesos(interes)} y el recargo cuesta {pesos(cubrir - pagar_hoy)}.")

decision, prediccion, modelos = st.tabs(["Decisión", "Pronóstico", "Modelos"])

with decision:
    st.subheader("¿Qué habría pasado al esperar en vez de cubrir?")
    x, y, z = st.columns(3)
    x.metric("Veces que convenía cubrir", f"{numero((extra > 0).mean() * 100, 0)} %")
    y.metric("Caso malo (5 % peor): esperar costó más de", pesos(extra.quantile(0.95)))
    z.metric("Caso bueno (5 % mejor): esperar ahorró más de", pesos(-extra.quantile(0.05)))

    cuentas, bordes = np.histogram(extra / 1e6, bins=30)
    barras = pd.DataFrame({"Sobrecosto de esperar (millones)": ((bordes[:-1] + bordes[1:]) / 2).round(1),
                           "Días": cuentas})
    st.bar_chart(barras, x="Sobrecosto de esperar (millones)", y="Días")
    st.caption("A la derecha de cero, esperar salió más caro que cubrir. A la izquierda, más barato. Con recargo 0 se compara contra pagar hoy.")

    st.subheader("La decisión en tres frases")
    st.markdown("""
1. **Qué recomiendo:** no esperar, y asegurar el precio hoy: pagando ya, si la caja rinde menos de 7,8 % anual, o con cobertura, si rinde más o no hay caja.
2. **Por qué:** ningún modelo predice de forma confiable la tasa a tres meses, y en toda la historia, en el 5 % de los peores casos, esperar habría costado más de $49,5 millones sobre una factura de USD 100.000.
3. **Qué tan seguro estoy y qué lo cambiaría:** con seguridad moderada, porque desde 2023 esperar convino el 68 % de las veces; cambiaría si la empresa puede absorber un alza fuerte o si el banco cobra un recargo mucho mayor que el estimado.
""")

with prediccion:
    st.subheader("¿Cuánto valdrá el dólar?")
    for _, f in pronostico.iterrows():
        rango = "" if pd.isna(f["bajo"]) else f" (9 de cada 10 casos: ${numero(f['bajo'], 0)} a ${numero(f['alto'], 0)})"
        st.markdown(f"- **{f['horizonte']}:** ${numero(f['pronostico'], 2)}{rango}")
    st.caption("A tres meses se usa la tasa de hoy, porque ningún modelo la superó en prueba.")

with modelos:
    st.subheader("Cuánto se equivoca cada modelo")
    horizonte = st.radio("Horizonte", ["Un día", "Tres meses"], horizontal=True)
    t = errores[errores["horizonte"] == horizonte].pivot(index="modelo", columns="periodo", values="falla en pesos")
    t = t[["validación", "prueba"]].rename(columns={"validación": "Validación 2020–2022", "prueba": "Prueba 2023 en adelante"})
    st.dataframe(t.style.format("{:.2f}"), width="stretch")
    st.caption("Error promedio en pesos por dólar. Menos es mejor. El modelo se escogió con validación.")

st.caption("Fuente: TRM, Superintendencia Financiera de Colombia, datos.gov.co (32sa-8pi3), CC BY-SA 4.0. "
           "El recargo es un supuesto, no una cotización.")
