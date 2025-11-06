# ventas_view.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from db import conectar
from datetime import datetime

class VentasVentana(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Ventas - Fogón EMD")
        self.geometry("950x550")
        self.resizable(True, True)

        self.conexion = conectar()
        self.cursor = self.conexion.cursor()

        # Productos disponibles
        ctk.CTkLabel(self, text="🛒 Ventas", font=("Arial", 22, "bold")).pack(pady=10)

        frame = ctk.CTkFrame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Lista de productos
        self.tabla_productos = ttk.Treeview(frame, columns=("ID", "Nombre", "Precio", "Stock"), show="headings", height=12)
        self.tabla_productos.pack(side="left", padx=10)
        for col, ancho in [("ID", 50), ("Nombre", 200), ("Precio", 100), ("Stock", 100)]:
            self.tabla_productos.heading(col, text=col)
            self.tabla_productos.column(col, width=ancho, anchor="center")

        self.cargar_productos()

        # Ticket (productos seleccionados)
        self.ticket = ttk.Treeview(frame, columns=("Producto", "Cantidad", "Subtotal"), show="headings", height=12)
        self.ticket.pack(side="right", padx=10)
        for col, ancho in [("Producto", 200), ("Cantidad", 100), ("Subtotal", 100)]:
            self.ticket.heading(col, text=col)
            self.ticket.column(col, width=ancho, anchor="center")

        # Campos
        ctk.CTkLabel(self, text="Cantidad:").pack()
        self.cantidad_entry = ctk.CTkEntry(self, placeholder_text="Ej. 1")
        self.cantidad_entry.pack(pady=5)

        # Botones
        ctk.CTkButton(self, text="Agregar al Ticket", command=self.agregar_ticket).pack(pady=5)
        ctk.CTkButton(self, text="Eliminar del Ticket", command=self.eliminar_ticket).pack(pady=5)
        ctk.CTkButton(self, text="Finalizar Venta", command=self.finalizar_venta).pack(pady=10)

        # Total
        self.total_label = ctk.CTkLabel(self, text="Total: $0.00", font=("Arial", 18, "bold"))
        self.total_label.pack(pady=10)
        # Ajustar comportamiento de redimensionamiento
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.update()


        self.total = 0
        self.items_ticket = []

    def cargar_productos(self):
        """Carga los productos desde la base de datos"""
        for row in self.tabla_productos.get_children():
            self.tabla_productos.delete(row)

        self.cursor.execute("SELECT id_producto, nombre, precio, stock FROM productos")
        for prod in self.cursor.fetchall():
            self.tabla_productos.insert("", "end", values=prod)

    def agregar_ticket(self):
        """Agrega el producto seleccionado al ticket"""
        seleccionado = self.tabla_productos.selection()
        if not seleccionado:
            messagebox.showwarning("Atención", "Selecciona un producto.")
            return

        cantidad = self.cantidad_entry.get()
        if not cantidad.isdigit() or int(cantidad) <= 0:
            messagebox.showwarning("Cantidad inválida", "Ingresa una cantidad válida.")
            return
        cantidad = int(cantidad)

        datos = self.tabla_productos.item(seleccionado)["values"]
        id_producto, nombre, precio, stock = datos

        # 🔥 Aseguramos que precio sea número
        try:
            precio = float(precio)
        except ValueError:
            messagebox.showerror("Error", f"El precio del producto '{nombre}' no es válido.")
            return

        if cantidad > stock:
            messagebox.showwarning("Sin stock", "No hay suficiente stock para esta venta.")
            return

        subtotal = precio * cantidad
        self.ticket.insert("", "end", values=(nombre, cantidad, f"${subtotal:.2f}"))
        self.items_ticket.append((id_producto, cantidad, subtotal))
        self.total += subtotal
        self.total_label.configure(text=f"Total: ${self.total:.2f}")
        self.cantidad_entry.delete(0, "end")

    def eliminar_ticket(self):
        """Elimina un producto del ticket"""
        seleccionado = self.ticket.selection()
        if not seleccionado:
            messagebox.showwarning("Atención", "Selecciona un producto del ticket.")
            return

        datos = self.ticket.item(seleccionado)["values"]
        subtotal = float(datos[2].replace("$", ""))
        self.total -= subtotal
        self.total_label.configure(text=f"Total: ${self.total:.2f}")
        self.ticket.delete(seleccionado)

    def finalizar_venta(self):
        """Guarda la venta, actualiza el inventario y muestra el ticket"""
        if not self.items_ticket:
            messagebox.showwarning("Vacío", "No hay productos en el ticket.")
            return

        try:
            # Insertar venta
            self.cursor.execute("INSERT INTO ventas (fecha, total, metodo_pago) VALUES (%s, %s, %s)",
                                (datetime.now(), self.total, "Efectivo"))
            id_venta = self.cursor.lastrowid

            # Insertar detalle y actualizar stock
            for id_prod, cantidad, subtotal in self.items_ticket:
                self.cursor.execute("INSERT INTO detalle_venta (id_venta, id_producto, cantidad, subtotal) VALUES (%s, %s, %s, %s)",
                                    (id_venta, id_prod, cantidad, subtotal))
                self.cursor.execute("UPDATE productos SET stock = stock - %s WHERE id_producto = %s",
                                    (cantidad, id_prod))

            self.conexion.commit()

            # Importar y abrir ticket
            from ticket_view import TicketVentana
            datos_ticket = []
            for item in self.items_ticket:
                id_prod, cantidad, subtotal = item
                self.cursor.execute("SELECT nombre FROM productos WHERE id_producto = %s", (id_prod,))
                nombre = self.cursor.fetchone()[0]
                datos_ticket.append((nombre, cantidad, subtotal))

            TicketVentana(self, datos_ticket, self.total)

            messagebox.showinfo("Venta registrada", "✅ Venta realizada con éxito.")

            # Reiniciar la venta actual
            self.ticket.delete(*self.ticket.get_children())
            self.total = 0
            self.items_ticket = []
            self.total_label.configure(text="Total: $0.00")
            self.cargar_productos()

        except Exception as e:
            self.conexion.rollback()
            messagebox.showerror("Error", f"No se pudo registrar la venta:\n{e}")
