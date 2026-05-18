from kivy.uix.screenmanager import Screen
from kivy.app import App

class PantallaConfiguracion(Screen):
    def al_cambiar_modo_oscuro(self, switch_instancia, valor_activo):
        """
        Esta función se activa cuando mueves el interruptor.
        Llama a la función 'cambiar_tema' que está en el MAIN.PY
        """
        app = App.get_running_app()
        if hasattr(app, 'cambiar_tema'):
            app.cambiar_tema(valor_activo)

    def cambiar_notificaciones(self, instance, valor):
        """Maneja el switch de notificaciones"""
        print(f"Notificaciones: {'ON' if valor else 'OFF'}")

    def volver(self):
        """Regresa a la pantalla principal"""
        self.manager.current = "principal"