"""Informe reproducible de ventas de mobiliario de baño."""
from pathlib import Path
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent
CAMPOS = "Pedido Fecha Zona Cliente Modelo Acabado Unidades Precio".split()


def ejemplo():
    """Un pedido pertenece a un cliente y una zona. El precio no incluye IVA."""
    rng = random.Random(2026)
    filas = []
    for i in range(360):
        mes = i // 30 + 1
        fecha = pd.Timestamp(2026, mes, rng.randint(1, 28))
        zona = rng.choice(["Centro", "Norte", "Sur", "Este"])
        cliente = f"{zona}-{rng.randint(1, 12):02}"
        for _ in range(rng.randint(1, 3)):
            modelo, precio = rng.choice([("Delta", 210), ("Vela", 265), ("Lago", 315)])
            acabado = rng.choice(["Roble", "Blanco", "Nogal"])
            linea = [f"P{i+1:04}", fecha, zona, cliente, modelo, acabado]
            filas.append(linea + [rng.randint(1, 5), precio])
            if rng.random() < 0.08:
                filas.append(linea + [-1, precio])
    return pd.DataFrame(filas, columns=CAMPOS)


def analizar(datos):
    df = datos[CAMPOS].copy()
    if df.isna().any().any():
        raise ValueError("Hay campos vacíos")
    df["Fecha"] = pd.to_datetime(df.Fecha, errors="raise")
    for campo in ["Precio", "Unidades"]:
        df[campo] = pd.to_numeric(df[campo], errors="raise")
    if (df.Precio <= 0).any() or (df.Unidades % 1 != 0).any() or (df.Unidades == 0).any():
        raise ValueError("Usa precios positivos y cantidades enteras distintas de cero")
    df["Mes"] = df.Fecha.dt.strftime("%Y-%m")
    df["Neto"] = (df.Unidades * df.Precio).round(2)
    df["Devoluciones"] = -df.Neto.clip(upper=0)
    df["Bruto"] = df.Neto.clip(lower=0)
    df["Compra"] = df.Pedido.where(df.Unidades > 0)

    def resumir(campo):
        tabla = df.groupby(campo).agg(
            Pedidos=("Compra", "nunique"), Unidades=("Unidades", "sum"),
            Bruto=("Bruto", "sum"), Devoluciones=("Devoluciones", "sum"),
            Neto=("Neto", "sum"))
        tabla["Ticket"] = (tabla.Neto / tabla.Pedidos.where(tabla.Pedidos > 0)).round(2)
        return tabla.reset_index()

    df["Periodo"] = "Total"
    return {campo: resumir(campo) for campo in
            ["Periodo", "Mes", "Zona", "Cliente", "Modelo", "Acabado"]} | {"Zona y acabado": resumir(["Zona", "Acabado"])}


def graficos(tablas, destino):
    fig, ejes = plt.subplots(1, 2, figsize=(11, 3.8), width_ratios=[1.6, 1],
                             layout="constrained")
    mes = tablas["Mes"]
    zona = tablas["Zona"].sort_values("Neto")
    ejes[0].plot(mes.Mes.str[5:], mes.Neto / 1000, marker="o", color="#105653")
    ejes[0].set_title("Ventas netas por mes · miles de €", loc="left")
    barras = ejes[1].barh(zona.Zona, zona.Neto / 1000, color="#345477")
    ejes[1].bar_label(barras, fmt="%.1f", padding=4)
    ejes[1].margins(x=.25)
    ejes[1].set_title("Ventas por zona · miles de €", loc="left")
    for eje in ejes:
        eje.spines[["top", "right"]].set_visible(False)
        eje.grid(axis="y", alpha=.15)
    fig.savefig(destino, dpi=120)
    plt.close(fig)


def escribir(hojas, destino, imagen=None):
    with pd.ExcelWriter(destino, engine="xlsxwriter", datetime_format="dd/mm/yyyy",
                        engine_kwargs={"options": {"strings_to_formulas": False}}) as libro:
        euros = libro.book.add_format({"num_format": '#,##0.00 "€"'})
        for nombre, tabla in hojas.items():
            tabla.to_excel(libro, sheet_name=nombre, index=False, header=False, startrow=1)
            hoja = libro.sheets[nombre]
            hoja.freeze_panes(1, 1)
            hoja.add_table(0, 0, len(tabla), len(tabla.columns)-1,
                           {"style": "Table Style Medium 4",
                            "columns": [{"header": c} for c in tabla]})
            for i, c in enumerate(tabla):
                moneda = c in ["Precio", "Neto", "Devoluciones", "Bruto", "Ticket"]
                hoja.set_column(i, i, 19, euros if moneda else None)
            if nombre == "Periodo" and imagen:
                hoja.write("A4", "Mobiliario de baño · 2026 · Datos ficticios · Importes sin IVA")
                hoja.insert_image("A6", str(imagen), {"x_scale": .76, "y_scale": .76})


def main():
    origen = BASE / "ventas.xlsx"
    if not origen.exists():
        escribir({"Ventas": ejemplo()}, origen)
    tablas = analizar(pd.read_excel(origen, sheet_name="Ventas"))
    imagen = BASE / "ventas.png"
    graficos(tablas, imagen)
    escribir(tablas, BASE / "informe.xlsx", imagen)
    print(tablas["Periodo"].to_string(index=False))


if __name__ == "__main__":
    main()
