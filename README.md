# Análisis de ventas de mobiliario de baño

¿Qué zona factura más y cuál tiene el mayor importe por pedido? Este caso de 2026 usa datos ficticios. El programa lee un Excel con pandas, calcula indicadores comerciales y genera un informe Excel con gráficos de Matplotlib.

**Norte lidera las ventas netas con 145.380 €** y 91 pedidos. Sur alcanza el mayor importe medio por pedido (1.687,65 €), aunque registra 81 pedidos. Examinaría las devoluciones de Sur antes de recomendar una campaña para aumentar su volumen. Ascienden a 4.780 €, la cifra más alta entre las cuatro zonas.

![Ventas mensuales y comparación por zona en miles de euros](ventas.png)

## Resultados del ejemplo

| Indicador | Resultado |
| --- | ---: |
| Pedidos con compra | 360 |
| Unidades netas | 2.105 |
| Ventas antes de devoluciones | 570.305 € |
| Devoluciones | 15.570 € |
| Ventas netas sin IVA | 554.735 € |
| Importe neto por pedido | 1.540,93 € |

## Ejecución en Windows con VS Code

Abre la carpeta del proyecto en VS Code. En Terminal → Nuevo terminal ejecuta una línea cada vez con Python 3.11 o 3.12.

~~~powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe ventas.py
.venv\Scripts\python.exe -m unittest
~~~

En Linux o macOS crea el entorno con python3 -m venv .venv y usa .venv/bin/python en las tres órdenes restantes.

## Archivos y criterios

- [ventas.xlsx](ventas.xlsx) contiene 776 líneas en la hoja Ventas. Si falta, el programa reproduce el ejemplo con una semilla fija.
- [ventas.py](ventas.py) valida campos, agrupa las operaciones y genera los resultados. Cierra los libros de Excel antes de ejecutarlo.
- [informe.xlsx](informe.xlsx) incluye el resumen, los gráficos y seis desgloses con filtros. Este archivo y ventas.png se sobrescriben al ejecutar el programa.
- [test_ventas.py](test_ventas.py) comprueba el recuento de pedidos, las devoluciones, la conciliación y el rechazo de precios negativos.

Cada fila indica pedido, fecha, zona, cliente, modelo, acabado, cantidad y precio unitario sin IVA. Las devoluciones llevan cantidad negativa y precio positivo. El ejemplo las imputa al mismo mes que la compra. Cada línea cuenta, aunque se repitan modelo y acabado.

El neto suma cantidad por precio. El importe medio divide el neto entre pedidos distintos con al menos una línea positiva dentro de cada grupo. Un pedido puede incluir varios modelos, así que sumar sus recuentos duplicaría pedidos. Los importes sí se pueden sumar.

## Práctica

Haz una copia de la carpeta. Duplica una línea de venta en ventas.xlsx y cambia solo Unidades a -1. Ejecuta ventas.py de nuevo. El neto debe bajar exactamente un precio unitario y el número de pedidos debe mantenerse.

Utiliza solo datos ficticios en la copia pública, también en los informes y gráficos generados.

[Sebastián Merlo Pradas](https://sebastianweb.es)
