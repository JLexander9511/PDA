import os
import sys
from datetime import date
from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidgetItem, QMessageBox
from PySide6.QtCore import Qt, QFile, QDate
from PySide6.QtUiTools import QUiLoader
from pydantic import ValidationError

# Ensure the project root is on sys.path when this widget is executed directly.
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from core.task_manager import TaskManager
from core.models import TaskCreateSchema


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, '_MEIPASS', os.path.abspath('.'))
    return os.path.join(base_path, relative_path)


class TaskWidget(QWidget):
    def __init__(self, task_manager: TaskManager):
        super().__init__()
        self.task_manager = task_manager
        self.drag_position = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.load_ui()
        self.setup_ui()
        self.refresh_tasks()

    def load_ui(self):
        print(f"Loading UI from: {resource_path('ui/widget_tasks.ui')}")
        loader = QUiLoader()
        file = QFile(resource_path("ui/widget_tasks.ui"))
        if not file.open(QFile.ReadOnly):
            print(f"Error cargando UI: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        print("UI loaded successfully")
        file.close()

        layout = QVBoxLayout(self)
        layout.addWidget(self.ui)
        layout.setContentsMargins(0, 0, 0, 0)
        self.resize(self.ui.size())

    def setup_ui(self):
        self.ui.input_fecha.setDate(QDate.currentDate())
        self.ui.btn_agregar_tarea.clicked.connect(self.handle_add_task)
        self.ui.btn_refrescar.clicked.connect(self.refresh_tasks)
        self.ui.btn_marcar_como_hecha.clicked.connect(self.mark_selected_completed)
        self.ui.list_tareas.itemSelectionChanged.connect(self.update_selection_state)
        self.update_selection_state()

    def refresh_tasks(self):
        self.ui.list_tareas.clear()
        tareas = self.task_manager.get_pending_tasks()

        if not tareas:
            self.ui.list_tareas.addItem("🎉 No hay tareas pendientes.")
            self.update_selection_state()
            return

        for tarea in tareas:
            due = tarea.due_date.strftime("%d/%m/%Y") if tarea.due_date else "Sin fecha"
            item = QListWidgetItem(f"{tarea.title} — {due}")
            item.setData(Qt.ItemDataRole.UserRole, tarea.id)
            item.setToolTip(tarea.description or "Sin descripción")
            self.ui.list_tareas.addItem(item)

        self.update_selection_state()

    def get_selected_task_id(self):
        item = self.ui.list_tareas.currentItem()
        if item:
            return item.data(Qt.ItemDataRole.UserRole)
        return None

    def update_selection_state(self):
        self.ui.btn_marcar_como_hecha.setEnabled(bool(self.get_selected_task_id()))

    def mark_selected_completed(self):
        task_id = self.get_selected_task_id()
        if not task_id:
            QMessageBox.information(self, "Seleccionar tarea", "Selecciona primero una tarea pendiente.")
            return

        if self.task_manager.mark_completed(task_id):
            QMessageBox.information(self, "Tarea completada", "La tarea fue marcada como completada.")
            self.refresh_tasks()
        else:
            QMessageBox.warning(self, "Error", "No se pudo completar la tarea seleccionada.")

    def handle_add_task(self):
        title = self.ui.input_titulo.text().strip()
        description = self.ui.input_descripcion.toPlainText().strip()
        qdate = self.ui.input_fecha.date()
        due_date = date(qdate.year(), qdate.month(), qdate.day())

        try:
            task_data = TaskCreateSchema(
                title=title,
                description=description or None,
                due_date=due_date
            )
            self.task_manager.add_task(task_data)
            QMessageBox.information(self, "Tarea agregada", "Tu tarea fue creada correctamente.")
            self.clear_form()
            self.refresh_tasks()
        except ValidationError as e:
            errors = "; ".join([err["msg"] for err in e.errors()])
            QMessageBox.warning(self, "Datos inválidos", f"Revisa los datos: {errors}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"No se pudo guardar la tarea: {exc}")

    def clear_form(self):
        self.ui.input_titulo.clear()
        self.ui.input_descripcion.clear()
        self.ui.input_fecha.setDate(QDate.currentDate())

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
