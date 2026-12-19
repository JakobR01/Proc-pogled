import sys
from PySide6.QtWidgets import QApplication
from okno import Window

app = QApplication(sys.argv)
okno = Window()
okno.show()
sys.exit(app.exec()) #exec teče, dokler okna ne zapremo
