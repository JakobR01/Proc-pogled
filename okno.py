from PySide6.QtCore import QThread, QTimer, Signal
from PySide6.QtWidgets import QMainWindow, QLineEdit, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from podatki import readProcesses

STOLPCI = ['PID', 'Ime', 'Uporabnik', 'Stanje', 'CPU %', 'Pomnilnik (MB)']


class BeriProcese(QThread):
    prebrano = Signal(list)

    def run(self):
        self.prebrano.emit(readProcesses()) 


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Procmon - pregled procesov')
        self.resize(900, 600)

        self.tabela = QTableWidget(0, len(STOLPCI))
        self.tabela.setHorizontalHeaderLabels(STOLPCI)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers) #podatke samo gledamo
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows) #klik izbere celo vrstico
        self.tabela.verticalHeader().hide()
        self.tabela.setAutoScroll(False) #da tabela ob osvežitvi ne skoči k izbrani vrstici

        self.iskanje = QLineEdit()
        self.iskanje.setPlaceholderText('Išči po imenu ...')

        vsebina = QWidget()
        postavitev = QVBoxLayout(vsebina)
        postavitev.addWidget(self.iskanje)
        postavitev.addWidget(self.tabela)
        self.setCentralWidget(vsebina)

        self.nit = BeriProcese() #self, da nit ne izgine, ko se metoda konča
        self.nit.prebrano.connect(self.prikazi)
        self.osvezi()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.osvezi) 
        self.timer.start(1000)

    def prikazi(self, procesi):
        pidSelected = self.tabela.currentRow()
        if(pidSelected >= 0):
            pidSelected = int(self.tabela.item(pidSelected, 0).text())
        self.tabela.setRowCount(len(procesi))
        for i, proces in enumerate(procesi):
            self.tabela.setItem(i, 0, QTableWidgetItem(str(proces['pid'])))
            self.tabela.setItem(i, 1, QTableWidgetItem(proces['ime']))
            self.tabela.setItem(i, 2, QTableWidgetItem(proces['uporabnik']))
            self.tabela.setItem(i, 3, QTableWidgetItem(proces['stanje']))
            self.tabela.setItem(i, 4, QTableWidgetItem(f"{proces['cpu']:.1f}"))
            pomnilnik = '—' if proces['pomnilnik'] is None else f"{proces['pomnilnik']:.1f}"
            self.tabela.setItem(i, 5, QTableWidgetItem(pomnilnik))
            if(pidSelected == proces['pid']):
                self.tabela.selectRow(i)
        if pidSelected not in [p['pid'] for p in procesi]: #izbrani se je končal, da ne ostane izbran drug proces
            self.tabela.setCurrentCell(-1, -1)

    def osvezi(self):
        if not self.nit.isRunning(): #naenkrat samo eno branje, ker vsa uporabljajo isti slovar shranjeni
            self.nit.start()

    def closeEvent(self, event):
        self.timer.stop()
        self.nit.wait() 
        event.accept()
