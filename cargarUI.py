import sys
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile

class MiVentana(QWidget):
    def __init__(self, ui_file_path):
        super().__init__()
        
        # 1. Cargar el archivo .ui
        loader = QUiLoader()
        file = QFile(ui_file_path)
        
        if not file.open(QFile.ReadOnly):
            print(f"No se pudo abrir el archivo: {ui_file_path}")
            sys.exit(-1)
            
        # 2. Instanciar la interfaz
        self.ui = loader.load(file, self)
        file.close()

        # 3. Configurar la ventana principal
        # Si tu archivo .ui es un QWidget o QMainWindow, 
        # esto ajustará el layout automáticamente.
        self.setup_ui()

    def setup_ui(self):
        # Aquí puedes acceder a los objetos del .ui por su nombre
        # Ejemplo: self.ui.nombre_del_boton.clicked.connect(self.mi_funcion)
        self.setWindowTitle("Mi Aplicación PySide6")
        self.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Cambia 'mi_diseno.ui' por el nombre de tu archivo
    ventana = MiVentana("onboarding.ui")
    
    sys.exit(app.exec())