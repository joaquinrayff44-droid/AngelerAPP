import webbrowser
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.app import App

# --- CLASE PARA MANEJAR LA RESPUESTA DE GOOGLE ---
class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        
        # Mensaje que ve el usuario en el navegador
        html_response = """
        <html>
            <head><title>ANGELER - Acceso</title></head>
            <body style='text-align:center; font-family:sans-serif; padding-top:50px;'>
                <h1>Acceso Exitoso</h1>
                <p>ANGELER ha recibido los permisos de Google.</p>
                <p>Ya puedes cerrar esta ventana y volver a la aplicacion.</p>
                <script>
                    if(window.location.hash) {
                        window.location.search = window.location.hash.substring(1);
                    }
                </script>
            </body>
        </html>
        """
        self.wfile.write(html_response.encode('utf-8'))
        
        # Captura el token de la URL
        if "access_token=" in self.path:
            self.server.token_capturado = self.path.split("access_token=")[1].split("&")[0]
            self.server.login_completado = True

# --- CLASE PRINCIPAL DE LA PANTALLA ---
class PantallaLogin(Screen):
    
    def validar_campos(self):
        """
        Esta función se ejecuta cada vez que el usuario escribe.
        Habilita el botón turquesa solo si el email y la clave no están vacíos.
        """
        email = self.ids.correo.text
        password = self.ids.contrasena.text
        
        # Si ambos campos tienen texto, activamos el botón
        if len(email.strip()) > 0 and len(password.strip()) > 0:
            self.ids.btn_login_manual.disabled = False
            self.ids.btn_login_manual.opacity = 1
        else:
            # Si están vacíos, el botón se bloquea y se pone transparente
            self.ids.btn_login_manual.disabled = True
            self.ids.btn_login_manual.opacity = 0.6

    def iniciar_sesion_google(self):
        """Abre el navegador para loguearse con Google"""
        client_id = "174934160598-0i4g59ujc9541ba9ck5qek6kc9hk7g7l.apps.googleusercontent.com"
        redirect_uri = "http://localhost:8080"
        
        scopes = [
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile",
            "https://www.googleapis.com/auth/calendar"
        ]
        scope_final = "%20".join(scopes)
        
        url_google = (
            f"https://accounts.google.com/o/oauth2/v2/auth?"
            f"client_id={client_id}&"
            f"response_type=token&"
            f"scope={scope_final}&"
            f"redirect_uri={redirect_uri}"
        )

        threading.Thread(target=self._ejecutar_servidor_escucha, daemon=True).start()
        webbrowser.open(url_google)

    def _ejecutar_servidor_escucha(self):
        """Servidor temporal para recibir el token de Google"""
        server_address = ('localhost', 8080)
        httpd = HTTPServer(server_address, OAuthHandler)
        httpd.login_completado = False
        httpd.token_capturado = None
        
        httpd.handle_request() 
        httpd.handle_request() 
        
        if httpd.login_completado:
            app = App.get_running_app()
            app.usuario_actual = "Usuario Google"
            app.token_google = httpd.token_capturado
            Clock.schedule_once(lambda dt: self.ir_a_principal())
        
        httpd.server_close()

    def toggle_password(self):
        """Muestra u oculta los asteriscos de la contraseña"""
        campo = self.ids.contrasena
        campo.password = not campo.password
        # El texto del botón 'Ver' está definido en el .kv

    def login_manual(self):
        """Inicia sesión con los datos escritos en los cuadros"""
        App.get_running_app().usuario_actual = self.ids.correo.text
        self.ir_a_principal()

    def ir_a_principal(self):
        """Cambia a la pantalla del calendario"""
        self.manager.current = "principal"