from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMainWindow, QTableWidget, QTableWidgetItem
from podatki import readProcesses

STOLPCI = ['PID', 'Ime', 'Uporabnik', 'Stanje', 'CPU %', 'Pomnilnik (MB)']


class Okno(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Nadzornik')
        self.resize(900, 600)

        self.tabela = QTableWidget(0, len(STOLPCI))
        self.tabela.setHorizontalHeaderLabels(STOLPCI)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers) #podatke samo gledamo
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows) #klik izbere celo vrstico
        self.tabela.verticalHeader().hide()
        self.setCentralWidget(self.tabela)

        self.osvezi()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.osvezi) #brez oklepajev, ker funkcijo samo podamo
        self.timer.start(1000)

    def osvezi(self):
        pass
