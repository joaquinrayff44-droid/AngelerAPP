import threading
import requests
import webbrowser
from urllib.parse import quote
from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.image import AsyncImage
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.core.window import Window

# --- CLASE PARA LA TARJETA DE NOTICIA ---
class TarjetaNoticia(ButtonBehavior, BoxLayout):
    def __init__(self, url_noticia, color_fondo, **kwargs):
        super().__init__(**kwargs)
        self.url_noticia = url_noticia
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = 145
        self.padding = 10
        self.spacing = 15
        with self.canvas.before:
            Color(*color_fondo)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def on_release(self):
        if self.url_noticia:
            webbrowser.open(self.url_noticia)

# --- CLASE PRINCIPAL ---
class PantallaPrincipal(Screen):
    API_KEY = "087068e5851048d8b575718258696186" 
    FILTRO_SEGURIDAD = " -sexo -erotica -violencia -sangre -crimen -desnudos -horror -drogas"

    def on_enter(self, *args):
        self.cargar_noticias_bienestar()

    def cargar_noticias_bienestar(self):
        query = '("salud adulto mayor" OR "geriatría" OR "bienestar tercera edad")'
        query_final = query + self.FILTRO_SEGURIDAD
        threading.Thread(target=self._ejecutar_peticion_api, args=(query_final,), daemon=True).start()

    def buscar_noticia_especifica(self, texto_busqueda):
        if not texto_busqueda.strip(): return
        self.ids.contenedor_noticias.clear_widgets()
        self.ids.contenedor_noticias.add_widget(Label(text="Buscando contenido seguro...", color=(0,0,0,1)))
        query_usuario = f"({texto_busqueda})" + self.FILTRO_SEGURIDAD
        threading.Thread(target=self._ejecutar_peticion_api, args=(query_usuario,), daemon=True).start()

    def _ejecutar_peticion_api(self, query):
        try:
            url = f"https://newsapi.org/v2/everything?q={query}&language=es&sortBy=publishedAt&apiKey={self.API_KEY}"
            response = requests.get(url, timeout=10)
            data = response.json()
            if data.get("status") == "ok" and data.get("totalResults", 0) > 0:
                Clock.schedule_once(lambda dt: self.dibujar_secciones_noticias(data["articles"][:12]))
            else:
                Clock.schedule_once(lambda dt: self.mostrar_mensaje_vacio())
        except: pass

    def compartir_por_whatsapp(self, titulo, url):
        mensaje = f"Hola, mira esta noticia de Bienestar Mayor: {titulo} - {url}"
        webbrowser.open(f"https://wa.me/?text={quote(mensaje)}")

    def dibujar_secciones_noticias(self, lista_articulos):
        container = self.ids.contenedor_noticias
        container.clear_widgets()
        for i, art in enumerate(lista_articulos):
            color_tarjeta = (1, 1, 1, 1) if i % 2 == 0 else (0.85, 0.88, 0.9, 1)
            card = TarjetaNoticia(url_noticia=art.get('url'), color_fondo=color_tarjeta)
            
            ruta_img = art.get('urlToImage')
            img = AsyncImage(source=ruta_img, size_hint_x=None, width=110, allow_stretch=True, keep_ratio=False) if ruta_img else Widget(size_hint_x=None, width=110)

            text_box = BoxLayout(orientation='vertical', spacing=5)
            tit_txt = art.get('title', 'Noticia')
            lbl_tit = Label(text=f"[b]{tit_txt[:75]}...[/b]", markup=True, color=(0,0,0,1), font_size='15sp', text_size=(Window.width * 0.5, None), halign='left', valign='top')
            
            btn_wa = Button(text="Enviar por WhatsApp", size_hint=(None, None), size=(165, 35), background_normal='', background_color=(0.15, 0.65, 0.15, 1), color=(1,1,1,1), font_size='11sp', bold=True)
            btn_wa.bind(on_release=lambda x, t=tit_txt, u=art.get('url'): self.compartir_por_whatsapp(t, u))

            text_box.add_widget(lbl_tit)
            text_box.add_widget(btn_wa)
            card.add_widget(img)
            card.add_widget(text_box)
            container.add_widget(card)

    def mostrar_mensaje_vacio(self):
        self.ids.contenedor_noticias.clear_widgets()
        self.ids.contenedor_noticias.add_widget(Label(text="No hay resultados seguros.", color=(0,0,0,1)))

    def abrir_menu(self):
        menu_layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        menu_popup = Popup(title='Opciones', content=menu_layout, size_hint=(0.7, 1), pos_hint={'x': 0}, auto_dismiss=True)
        
        with menu_layout.canvas.before:
            Color(0.98, 0.98, 0.98, 1)
            self.rect_bg = Rectangle(pos=menu_layout.pos, size=menu_layout.size)
        menu_layout.bind(pos=self._update_menu_bg, size=self._update_menu_bg)

        btn_inicio = Button(text="Inicio", size_hint_y=None, height=60, background_normal='', background_color=(1,1,1,1), color=(0,0,0,1), bold=True)
        btn_inicio.bind(on_release=menu_popup.dismiss)

        btn_cal = Button(text="Calendario", size_hint_y=None, height=60, background_normal='', background_color=(1,1,1,1), color=(0,0,0,1), bold=True)
        btn_cal.bind(on_release=lambda x: self.navegar_y_cerrar("calendario", menu_popup))

        btn_perfil = Button(text="Mi Perfil", size_hint_y=None, height=60, background_normal='', background_color=(1,1,1,1), color=(0,0,0,1), bold=True)
        btn_perfil.bind(on_release=lambda x: self.navegar_y_cerrar("perfil", menu_popup))

        btn_salir = Button(text="Cerrar Sesión", size_hint_y=None, height=60, background_normal='', background_color=(0.85, 0.2, 0.2, 1), color=(1,1,1,1), bold=True)
        btn_salir.bind(on_release=lambda x: self.navegar_y_cerrar("login", menu_popup))

        menu_layout.add_widget(btn_inicio)
        menu_layout.add_widget(btn_cal)
        menu_layout.add_widget(Widget()) 
        menu_layout.add_widget(btn_salir)
        
        menu_popup.open()

    def _update_menu_bg(self, instance, value):
        self.rect_bg.pos = instance.pos
        self.rect_bg.size = instance.size

    def navegar_y_cerrar(self, destino, popup):
        popup.dismiss()
        if self.manager and destino in self.manager.screen_names:
            self.manager.current = destino

    def navegar_a(self, destino):
        if self.manager and destino in self.manager.screen_names:
            self.manager.current = destino