import unittest
from ventas import analizar, ejemplo


class VentasTest(unittest.TestCase):
    def test_pedido_con_devolucion(self):
        datos = ejemplo().iloc[:3].copy()
        datos["Pedido"] = "A"
        datos["Precio"] = [100, 50, 100]
        datos["Unidades"] = [2, 1, -1]
        total = analizar(datos)["Periodo"].iloc[0]
        self.assertEqual((total.Pedidos, total.Unidades, total.Bruto,
                          total.Devoluciones, total.Neto, total.Ticket),
                         (1, 2, 250, 100, 150, 150))

    def test_cuadre(self):
        tablas = analizar(ejemplo())
        for tabla in tablas.values():
            self.assertEqual(tabla.Neto.sum(), tablas["Periodo"].Neto.sum())

    def test_precio_invalido(self):
        datos = ejemplo()
        datos.loc[0, "Precio"] = -5
        with self.assertRaises(ValueError):
            analizar(datos)
