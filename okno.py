import psutil
from PySide6.QtCore import QThread, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QInputDialog, QLabel, QMainWindow, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from podatki import readProcesses, koncajProces
from winapi import pomnilnik, casDelovanja
from graf import Graf

STOLPCI = ['PID', 'Ime', 'Uporabnik', 'Stanje', 'CPU %', 'Pomnilnik (MB)']
KLJUCI = ['pid', 'ime', 'uporabnik', 'stanje', 'cpu', 'pomnilnik']

class BeriProcese(QThread):
    prebrano = Signal(list)

    def run(self):
        self.prebrano.emit(readProcesses()) 


class Window(QMainWindow):
    def __init__(self):
        super().__init__()

        self.procesi = []
        self.stolpec=4
        self.padajoce = True

        self.setWindowTitle('Procmon - pregled procesov')
        self.resize(900, 600)

        self.tabela = QTableWidget(0, len(STOLPCI))
        self.tabela.setHorizontalHeaderLabels(STOLPCI)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers) #podatke samo gledamo
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows) #klik izbere celo vrstico
        self.tabela.verticalHeader().hide()
        self.tabela.setAutoScroll(False) #da tabela ob osvežitvi ne skoči k izbrani vrstici

        self.graf = Graf()
        self.glava = QLabel()

        self.iskanje = QLineEdit()
        self.iskanje.setPlaceholderText('Išči po imenu ...')

        self.gumbKoncaj = QPushButton('Končaj proces')
        self.gumbKoncaj.clicked.connect(self.klikKoncaj)
        self.gumbZamrzni = QPushButton('Zamrzni / nadaljuj')
        self.gumbPrioriteta = QPushButton('Spremeni prioriteto')

        gumbi = QHBoxLayout() #gumbi v eni vrstici
        gumbi.addWidget(self.gumbZamrzni)
        gumbi.addWidget(self.gumbPrioriteta)
        gumbi.addWidget(self.gumbKoncaj)

        vsebina = QWidget()
        postavitev = QVBoxLayout(vsebina)
        postavitev.addWidget(self.glava)
        postavitev.addWidget(self.graf)
        postavitev.addWidget(self.iskanje)
        postavitev.addWidget(self.tabela)
        postavitev.addLayout(gumbi)
        self.setCentralWidget(vsebina)

        self.nit = BeriProcese() #self, da nit ne izgine, ko se metoda konča
        self.nit.prebrano.connect(self.prikazi)
        self.osvezi()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.osvezi) 
        self.timer.start(1000)
        self.timer.timeout.connect(self.osveziGlavo)
        self.osveziGlavo()

        self.tabela.horizontalHeader().sectionClicked.connect(self.klikStolpec)
        self.iskanje.textChanged.connect(lambda: self.prikazi(self.procesi))

    def prikazi(self, procesi):
        self.procesi=procesi
        procesi = [p for p in procesi if self.iskanje.text().lower() in p['ime'].lower()]
        def kljuc(p):
            vrednost = p[KLJUCI[self.stolpec]]
            if vrednost is None: #None se ne da primerjati s številom
                return -1
            if isinstance(vrednost, str):
                return vrednost.lower()
            return vrednost
        procesi.sort(key=kljuc, reverse=self.padajoce) 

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

    def klikStolpec(self,stolpec):
        if(self.stolpec==stolpec):
            self.padajoce = not self.padajoce
        else:
            self.stolpec = stolpec
            self.padajoce = False
        self.prikazi(self.procesi)

    def klikKoncaj(self):
        izbran = self.tabela.currentRow()
        if(izbran<0):
            QMessageBox.warning(self, "Napaka", "Izberi proces, ki ga želiš končati")
            return
        pid = int(self.tabela.item(izbran, 0).text())
        ime = self.tabela.item(izbran, 1).text()
        odgovor = QMessageBox.question(self, "Končaj proces", f"Ali želiš končati proces {ime} (PID {pid})?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if(odgovor==QMessageBox.StandardButton.Yes):
            napaka = koncajProces(pid)
            self.osvezi()
            if(napaka is not None):
                QMessageBox.warning(self, "Napaka", napaka)

    def osveziGlavo(self):
        cpu = psutil.cpu_percent() 
        zasedeno, skupno, odstotek = pomnilnik()
        ure, minute = casDelovanja()
        self.glava.setText(f"CPU: {cpu:.1f} %   Pomnilnik: {zasedeno:.1f} / {skupno:.1f} GB ({odstotek} %)   Čas delovanja: {ure} h {minute} min")
        self.graf.dodaj(cpu, odstotek)
