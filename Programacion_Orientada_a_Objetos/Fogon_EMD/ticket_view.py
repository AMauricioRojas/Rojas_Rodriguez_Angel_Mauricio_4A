# ticket_view.py
import customtkinter as ctk
from datetime import datetime

class TicketVentana(ctk.CTkToplevel):
    def __init__(self, parent, datos_ticket, total):
        super().__init__(parent)
        self.title("Ticket de Venta - Fogón EMD")
        self.geometry("450x600")
        self.resizable(False, False)

        ctk.CTkLabel(self, text="🧾 TICKET DE VENTA", font=("Arial", 22, "bold")).pack(pady=10)

        # Información general
        info = ctk.CTkLabel(
            self,
            text=f"Fogón del Menudo\nDurango, México\nFecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\nCajero: Admin",
            font=("Arial", 14),
            justify="center"
        )
        info.pack(pady=5)

        # Separador
        ctk.CTkLabel(self, text="-------------------------------", font=("Consolas", 14)).pack(pady=5)

        # Encabezado del ticket
        header = ctk.CTkLabel(self, text=f"{'Producto':<14}{'Cant':<6}{'Subtotal':>8}", font=("Consolas", 14))
        header.pack()

        ctk.CTkLabel(self, text="-------------------------------", font=("Consolas", 14)).pack(pady=5)

        # Productos vendidos
        for producto, cantidad, subtotal in datos_ticket:
            linea = f"{producto:<14}{str(cantidad):<6}${subtotal:>7.2f}"
            ctk.CTkLabel(self, text=linea, font=("Consolas", 13)).pack(anchor="w", padx=20)

        ctk.CTkLabel(self, text="-------------------------------", font=("Consolas", 14)).pack(pady=5)

        # Total
        ctk.CTkLabel(self, text=f"TOTAL: ${total:.2f}", font=("Arial", 20, "bold"), text_color="#1E90FF").pack(pady=10)

        # Mensaje final
        ctk.CTkLabel(
            self,
            text="¡Gracias por su compra!\nVuelva pronto 😄",
            font=("Arial", 14),
            justify="center",
            text_color="#2E8B57"
        ).pack(pady=15)

        # Botón cerrar
        ctk.CTkButton(self, text="Cerrar Ticket", command=self.destroy, fg_color="#444", hover_color="#555").pack(pady=10)
