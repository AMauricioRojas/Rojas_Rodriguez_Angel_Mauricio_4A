# main.py
import customtkinter as ctk
from tkinter import messagebox
from db import conectar

# Configuración de la app
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("dark-blue")

class FogonEMD(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Fogón EMD - Punto de Venta")
        self.geometry("800x500")
        self.resizable(False, False)

        # Conexión a la base de datos
        self.conexion = conectar()
        if not self.conexion:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")
            self.destroy()
            return

        # Título principal
        titulo = ctk.CTkLabel(self, text="🔥 Fogón EMD - Punto de Venta 🔥", font=("Arial", 28, "bold"))
        titulo.pack(pady=30)

        # Frame principal
        frame = ctk.CTkFrame(self)
        frame.pack(pady=20)

        # Botones principales
        botones = [
            ("Registrar Venta", self.abrir_ventas),
            ("Inventario", self.abrir_inventario),
            ("Reportes", self.abrir_reportes),
            ("Salir", self.salir)
        ]

        for texto, comando in botones:
            btn = ctk.CTkButton(frame, text=texto, width=200, height=40, font=("Arial", 16), command=comando)
            btn.pack(pady=10)

    def abrir_ventas(self):
        from ventas_view import VentasVentana
        VentasVentana(self)


    def abrir_inventario(self):
        from inventario_view import InventarioVentana
        InventarioVentana(self)


    def abrir_reportes(self):
        messagebox.showinfo("Reportes", "Aquí abriremos los reportes próximamente.")

    def salir(self):
        if messagebox.askyesno("Salir", "¿Seguro que deseas salir?"):
            self.destroy()

if __name__ == "__main__":
    app = FogonEMD()
    app.mainloop()
