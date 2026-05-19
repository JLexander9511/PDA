import os
import sys
from PySide6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu, QMessageBox
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import QFile, Signal
from PySide6.QtUiTools import QUiLoader
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.models import Base, UserDB, UserSchema
from core.task_manager import TaskManager
from widgets.task_widget import TaskWidget
from services.notification_service import NotificationService


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, '_MEIPASS', os.path.abspath('.'))
    return os.path.join(base_path, relative_path)


class OnboardingWindow(QWidget):
    registration_completed = Signal()

    def __init__(self):
        super().__init__()
        self.load_ui()

    def load_ui(self):
        print(f"Loading onboarding UI from: {resource_path('ui/onboarding.ui')}")
        loader = QUiLoader()
        file = QFile(resource_path("ui/onboarding.ui"))
        if not file.open(QFile.ReadOnly):
            print(f"No se pudo abrir el archivo UI: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        print("Onboarding UI loaded successfully")
        file.close()
        self.resize(self.ui.size())
        self.setWindowTitle(self.ui.windowTitle())
        self.ui.btn_comenzar.clicked.connect(self.handle_registration)
        if hasattr(self.ui, 'btn_skip'):
            self.ui.btn_skip.clicked.connect(self.handle_skip)

    def handle_skip(self):
        QApplication.instance().quit()

    def handle_registration(self):
        name_input = self.ui.input_nombre.text().strip()

        try:
            valid_user = UserSchema(name=name_input)
            engine = create_engine("sqlite:///pda_data.db")
            Session = sessionmaker(bind=engine)
            with Session() as session:
                new_user = UserDB(name=valid_user.name)
                session.add(new_user)
                session.commit()

            QMessageBox.information(self, "PDA", f"¡Perfil creado con éxito, {valid_user.name}!")
            self.registration_completed.emit()
            self.close()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo crear el perfil: {e}")


def show_task_widget(Session, tray_icon):
    session = Session()
    user = session.query(UserDB).first()
    if not user:
        QMessageBox.warning(None, "PDA", "No se encontró un usuario registrado.")
        return None

    manager = TaskManager(session, user.id)
    widget = TaskWidget(manager)
    widget.show()
    widget.notification_service = NotificationService(manager, tray_icon)
    return widget


def change_user(Session, app, tray_icon):
    with Session() as session:
        user = session.query(UserDB).first()
        if user:
            session.delete(user)
            session.commit()

    if hasattr(app, 'task_widget') and app.task_widget:
        app.task_widget.close()
        app.task_widget = None

    onboarding = OnboardingWindow()
    onboarding.registration_completed.connect(lambda: setattr(app, 'task_widget', show_task_widget(Session, tray_icon)))
    onboarding.show()


def main():
    print("Starting PDA app...")
    app = QApplication(sys.argv)
    print("QApplication created")
    app.setQuitOnLastWindowClosed(False)

    print("Creating engine...")
    engine = create_engine("sqlite:///pda_data.db")
    print("Engine created")
    Base.metadata.create_all(engine)
    print("Tables created")
    Session = sessionmaker(bind=engine)
    print("Session maker created")

    print("Creating tray icon...")
    tray_icon = QSystemTrayIcon(QIcon(resource_path("assets/icon.png")), app)
    print("Tray icon created")
    tray_menu = QMenu()
    show_action = QAction("Mostrar Agenda", tray_menu)
    change_user_action = QAction("Cambiar Usuario", tray_menu)
    quit_action = QAction("Salir", tray_menu)
    tray_menu.addAction(show_action)
    tray_menu.addAction(change_user_action)
    tray_menu.addSeparator()
    tray_menu.addAction(quit_action)
    tray_icon.setContextMenu(tray_menu)
    tray_icon.show()
    print("Tray icon shown")

    print("Checking for existing user...")
    with Session() as session:
        user = session.query(UserDB).first()
    print(f"User found: {user is not None}")

    if user:
        print("Showing task widget...")
        app.task_widget = show_task_widget(Session, tray_icon)
        print("Task widget shown")
    else:
        print("Showing onboarding...")
        onboarding = OnboardingWindow()
        onboarding.registration_completed.connect(lambda: setattr(app, 'task_widget', show_task_widget(Session, tray_icon)))
        onboarding.show()
        print("Onboarding shown")

    show_action.triggered.connect(lambda: app.task_widget.show() if getattr(app, 'task_widget', None) else None)
    change_user_action.triggered.connect(lambda: change_user(Session, app, tray_icon))
    quit_action.triggered.connect(app.quit)

    print("Starting event loop...")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
