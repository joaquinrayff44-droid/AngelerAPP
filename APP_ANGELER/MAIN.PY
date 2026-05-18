import os
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.lang import Builder
from kivy.properties import ListProperty

# --- 1. IMPORTACIÓN DE CLASES EXTERNAS ---
from pantalla_login import PantallaLogin
from pantalla_principal import PantallaPrincipal
from pantalla_calendario import PantallaCalendario
from pantalla_perfil import PantallaPerfil
from pantalla_configuracion import PantallaConfiguracion

# --- 2. LÓGICA DE PANTALLA INICIO (Dentro del Main para evitar errores) ---
class PantallaInicio(Screen):
    def ir_login(self):
        if self.manager:
            self.manager.current = "login"

# --- 3. CLASE PRINCIPAL DE LA APP ---
class MiApp(App):
    # Propiedades dinámicas para el Modo Oscuro
    color_fondo = ListProperty([0.96, 0.97, 0.99, 1])
    color_texto = ListProperty([0.08, 0.25, 0.37, 1])
    color_tarjeta = ListProperty([1, 1, 1, 1])

    usuario_actual = "Usuario_Invitado" 
    token_google = None

    def build(self):
        self.title = "ANGELER"
        
        # Carga de archivos KV (Asegúrate de que existan en la carpeta styles)
        try:
            Builder.load_file("styles/pantalla_inicio.kv")
            Builder.load_file("styles/pantalla_login.kv")
            Builder.load_file("styles/pantalla_principal.kv")
            Builder.load_file("styles/pantalla_calendario.kv")
            Builder.load_file("styles/pantalla_perfil.kv")
            Builder.load_file("styles/pantalla_configuracion.kv")
        except Exception as e:
            print(f"Error al cargar archivos KV: {e}")

        # Gestor de pantallas con transición suave
        sm = ScreenManager(transition=FadeTransition())
        
        # Añadir todas las pantallas al gestor
        sm.add_widget(PantallaInicio(name="inicio"))
        sm.add_widget(PantallaLogin(name="login"))
        sm.add_widget(PantallaPrincipal(name='principal'))
        sm.add_widget(PantallaCalendario(name="calendario"))
        sm.add_widget(PantallaPerfil(name="perfil"))
        sm.add_widget(PantallaConfiguracion(name="configuracion"))

        return sm

    def cambiar_tema(self, modo_oscuro_activo):
        """Cambia los colores globales cuando se activa el switch en ajustes"""
        if modo_oscuro_activo:
            self.color_fondo = [0.12, 0.12, 0.12, 1]  # Gris oscuro
            self.color_texto = [0.95, 0.95, 0.95, 1]  # Blanco hueso
            self.color_tarjeta = [0.18, 0.18, 0.18, 1] # Gris tarjeta
        else:
            self.color_fondo = [0.96, 0.97, 0.99, 1]  # Celeste/Gris claro
            self.color_texto = [0.08, 0.25, 0.37, 1]  # Azul marino
            self.color_tarjeta = [1, 1, 1, 1]         # Blanco

if __name__ == "__main__":
    MiApp().run()