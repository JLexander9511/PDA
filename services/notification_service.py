from PySide6.QtCore import QObject, QTimer, Signal
from datetime import datetime
from core.task_manager import TaskManager

class NotificationService(QObject):
    # Señal para avisar a la UI si queremos actualizar algo cuando ocurra una alerta
    alert_triggered = Signal(str)

    def __init__(self, task_manager: TaskManager, tray_icon):
        super().__init__()
        self.task_manager = task_manager
        self.tray_icon = tray_icon
        
        # Timer para revisar tareas cada 60 segundos
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_upcoming_tasks)
        self.timer.start(60000) 
        
        # Guardamos IDs de tareas ya notificadas para no repetir avisos
        self.notified_ids = set()

    def check_upcoming_tasks(self):
        """Revisa si hay tareas para hoy que necesiten atención."""
        tasks = self.task_manager.get_todays_tasks()
        
        if tasks:
            for task in tasks:
                if task.id not in self.notified_ids:
                    self.send_native_notification(task.title, "Tienes un pendiente para hoy.")
                    self.notified_ids.add(task.id)

    def send_native_notification(self, title, message):
        """Dispara el aviso nativo en la esquina de la pantalla."""
        if self.tray_icon:
            self.tray_icon.showMessage(
                f"PDA: {title}",
                message,
                self.tray_icon.Icon.Information,
                5000 # Duración en milisegundos
            )
        self.alert_triggered.emit(title)