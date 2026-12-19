import sys
from PySide6.QtWidgets import QApplication
from okno import Okno

app = QApplication(sys.argv)
okno = Okno()
okno.show()
sys.exit(app.exec()) #exec teče, dokler okna ne zapremo
