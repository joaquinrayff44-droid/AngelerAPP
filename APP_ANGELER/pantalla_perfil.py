import threading
import requests
from kivy.uix.screenmanager import Screen
from kivy.app import App
from kivy.clock import Clock

class PantallaPerfil(Screen):
    def on_pre_enter(self, *args):
        """Se ejecuta al entrar a la pantalla para cargar los datos reales"""
        app = App.get_running_app()
        
        # Obtenemos el usuario guardado (que es el email si viene de Google)
        usuario_email = getattr(app, 'usuario_actual', 'Usuario Invitado')
        
        # 1. Configurar Email y Nombre
        if "@" in usuario_email:
            # Ponemos el email completo en el campo de abajo
            self.ids.email_usuario.text = usuario_email
            
            # Extraemos el nombre (lo que está antes del @) para el título
            nombre_limpio = usuario_email.split("@")[0].capitalize()
            self.ids.nombre_usuario.text = nombre_limpio
            
            # Ponemos la inicial en el avatar por si la foto tarda en cargar
            self.ids.inicial_avatar.text = nombre_limpio[0].upper()
        else:
            # Caso por defecto si no hay arroba
            self.ids.nombre_usuario.text = usuario_email
            self.ids.email_usuario.text = "Sesión Local"
            self.ids.inicial_avatar.text = usuario_email[0].upper() if usuario_email else "U"

        # 2. Intentar cargar la foto real de Google
        if app.token_google:
            threading.Thread(target=self.obtener_datos_google, args=(app.token_google,), daemon=True).start()

    def obtener_datos_google(self, token):
        try:
            # Pedimos a Google los datos del perfil
            response = requests.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {token}"}
            )
            if response.status_code == 200:
                datos = response.json()
                url_foto = datos.get("picture")
                nombre_completo = datos.get("name") # Google a veces nos da el nombre real completo
                
                # Actualizamos la interfaz desde el hilo principal
                Clock.schedule_once(lambda dt: self.actualizar_ui(url_foto, nombre_completo))
        except Exception as e:
            print(f"Error cargando datos de Google: {e}")

    def actualizar_ui(self, url, nombre):
        if url:
            self.ids.foto_google.source = url
            self.ids.inicial_avatar.opacity = 0 # Ocultamos la letra si hay foto
        if nombre:
            self.ids.nombre_usuario.text = nombre

    def cerrar_sesion(self):
        app = App.get_running_app()
        app.usuario_actual = "Usuario_Invitado"
        app.token_google = None
        self.manager.current = "login"

    def volver(self):
        self.manager.current = "principal"