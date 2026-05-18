import calendar
import threading
import re
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from kivy.uix.screenmanager import Screen
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.utils import get_color_from_hex
from kivy.clock import Clock
from kivy.app import App 

class PantallaCalendario(Screen):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.fecha_actual = datetime.now()
        self.fecha_seleccionada = None

    def on_enter(self, *args):
        self.inicializar_calendario()

    def inicializar_calendario(self):
        if not self.ids: return
        self.actualizar_cabecera()
        self.generar_dias()

    def actualizar_cabecera(self):
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                 "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        nombre_mes = meses[self.fecha_actual.month - 1]
        self.ids.mes_actual.text = f"{nombre_mes} {self.fecha_actual.year}"

    def generar_dias(self):
        self.ids.grid_dias.clear_widgets()
        cal = calendar.Calendar(firstweekday=6)
        semanas = cal.monthdatescalendar(self.fecha_actual.year, self.fecha_actual.month)
        hoy = datetime.now().date()
        for semana in semanas:
            for dia_dt in semana:
                if dia_dt.month != self.fecha_actual.month:
                    self.ids.grid_dias.add_widget(Button(background_color=(0,0,0,0), disabled=True))
                    continue
                
                btn = Button(
                    text=str(dia_dt.day), 
                    background_normal='', 
                    background_color=(1, 1, 1, 1), 
                    color=(0.1, 0.1, 0.1, 1)
                )
                
                # Color Turquesa para hoy
                if dia_dt == hoy:
                    btn.background_color = get_color_from_hex('#70B7B2')
                    btn.color = (1, 1, 1, 1)
                
                # Color Dorado para selección
                if self.fecha_seleccionada and dia_dt == self.fecha_seleccionada.date():
                    btn.background_color = get_color_from_hex('#FFD700')
                    btn.color = (0, 0, 0, 1)
                
                btn.bind(on_release=lambda inst, d=dia_dt: self.seleccionar_dia(d))
                self.ids.grid_dias.add_widget(btn)

    def navegar_mes(self, direccion):
        nuevo_mes = self.fecha_actual.month + direccion
        nuevo_anio = self.fecha_actual.year
        if nuevo_mes > 12: nuevo_mes = 1; nuevo_anio += 1
        elif nuevo_mes < 1: nuevo_mes = 12; nuevo_anio -= 1
        self.fecha_actual = self.fecha_actual.replace(year=nuevo_anio, month=nuevo_mes, day=1)
        self.fecha_seleccionada = None
        self.inicializar_calendario()
        self.ids.dia_seleccionado.text = "Selecciona un día."
        self.ids.eventos_contenedor.clear_widgets()

    def siguiente_mes(self): self.navegar_mes(1)
    def mes_anterior(self): self.navegar_mes(-1)

    def seleccionar_dia(self, fecha):
        self.fecha_seleccionada = datetime(fecha.year, fecha.month, fecha.day)
        self.ids.dia_seleccionado.text = f"Día: {fecha.strftime('%d/%m/%Y')}"
        self.generar_dias()
        self.ids.eventos_contenedor.clear_widgets()
        self.ids.eventos_contenedor.add_widget(Label(text="Buscando eventos...", color=(0,0,0,1)))
        threading.Thread(target=self._tarea_cargar_eventos, daemon=True).start()

    def crear_evento_nuevo(self, nombre, hora_texto):
        if not self.fecha_seleccionada: return
        if not nombre.strip(): return
        threading.Thread(target=self._tarea_subir_evento, args=(nombre, hora_texto), daemon=True).start()

    def _tarea_subir_evento(self, nombre, hora_texto):
        try:
            token = App.get_running_app().token_google
            creds = Credentials(token=token)
            service = build("calendar", "v3", credentials=creds)
            match_hora = re.search(r'(\d{1,2}):(\d{2})', hora_texto)
            if match_hora:
                hh, mm = match_hora.groups()
                dt_inicio = self.fecha_seleccionada.replace(hour=int(hh), minute=int(mm))
                dt_fin = dt_inicio + timedelta(minutes=60)
                nuevo_evento = {
                    'summary': nombre,
                    'start': {'dateTime': dt_inicio.isoformat(), 'timeZone': 'America/Lima'},
                    'end': {'dateTime': dt_fin.isoformat(), 'timeZone': 'America/Lima'},
                }
            else:
                fecha_iso = self.fecha_seleccionada.date().isoformat()
                nuevo_evento = {
                    'summary': nombre,
                    'start': {'date': fecha_iso},
                    'end': {'date': fecha_iso},
                }
            service.events().insert(calendarId='primary', body=nuevo_evento).execute()
            Clock.schedule_once(lambda dt: self._exito_creacion())
        except: pass

    def _tarea_cargar_eventos(self):
        try:
            token = App.get_running_app().token_google
            creds = Credentials(token=token)
            service = build("calendar", "v3", credentials=creds)
            inicio = self.fecha_seleccionada.replace(hour=0, minute=0, second=0).isoformat() + 'Z'
            fin = self.fecha_seleccionada.replace(hour=23, minute=59, second=59).isoformat() + 'Z'
            eventos_res = service.events().list(calendarId="primary", timeMin=inicio, timeMax=fin, singleEvents=True, orderBy="startTime").execute()
            eventos = eventos_res.get("items", [])
            Clock.schedule_once(lambda dt: self._actualizar_ui_eventos(eventos))
        except:
            Clock.schedule_once(lambda dt: self._actualizar_ui_eventos([]))

    def _actualizar_ui_eventos(self, lista_eventos):
        self.ids.eventos_contenedor.clear_widgets()
        if not lista_eventos:
            self.ids.eventos_contenedor.add_widget(Label(text="No hay notas para este día.", color=(0,0,0,1)))
            return

        for ev in lista_eventos:
            fila = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
            
            start = ev['start']
            if 'dateTime' in start:
                hora = start['dateTime'].split('T')[1][:5]
            else:
                hora = "Todo el día"
            
            # Etiqueta del evento
            lbl = Label(
                text=f"• [{hora}] {ev.get('summary', '(Sin título)')}", 
                color=(0, 0, 0, 1), 
                halign='left', 
                valign='middle'
            )
            lbl.bind(size=lambda s, w: setattr(s, 'text_size', (s.width, None)))
            
            # Botón eliminar con estilo
            btn_del = Button(
                text="Borrar", 
                size_hint_x=None, 
                width=80, 
                background_normal='',
                background_color=(0.8, 0.3, 0.3, 1), # Rojo suave
                color=(1,1,1,1),
                bold=True
            )
            btn_del.bind(on_release=lambda inst, eid=ev['id']: self.eliminar_evento(eid))
            
            fila.add_widget(lbl)
            fila.add_widget(btn_del)
            self.ids.eventos_contenedor.add_widget(fila)

    def eliminar_evento(self, event_id):
        threading.Thread(target=self._tarea_eliminar, args=(event_id,), daemon=True).start()

    def _tarea_eliminar(self, event_id):
        try:
            token = App.get_running_app().token_google
            creds = Credentials(token=token)
            service = build("calendar", "v3", credentials=creds)
            service.events().delete(calendarId='primary', eventId=event_id).execute()
            Clock.schedule_once(lambda dt: self._tarea_cargar_eventos())
        except: pass

    def _exito_creacion(self):
        self.ids.nuevo_evento_input.text = "" 
        self.ids.hora_evento_input.text = "" 
        self._tarea_cargar_eventos() 

    def ir_a_principal(self):
        self.manager.current = "principal"