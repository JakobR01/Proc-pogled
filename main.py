import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from okno import Window
from slog import SLOG

app = QApplication(sys.argv)
app.setStyle('Fusion') #privzeti slog Windows ne upošteva vseh naših barv
app.styleHints().setColorScheme(Qt.ColorScheme.Dark) #temna tudi naslovna vrstica
app.setStyleSheet(SLOG)
okno = Window()
okno.show()
sys.exit(app.exec()) #exec teče, dokler okna ne zapremo
