from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMainWindow, QTableWidget, QTableWidgetItem
from podatki import readProcesses

STOLPCI = ['PID', 'Ime', 'Uporabnik', 'Stanje', 'CPU %', 'Pomnilnik (MB)']


class Okno(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Procmon - pregled procesov')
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
        pidSelected = self.tabela.currentRow()
        if(pidSelected >= 0):
            pidSelected = int(self.tabela.item(pidSelected, 0).text())
        procesi = readProcesses()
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
