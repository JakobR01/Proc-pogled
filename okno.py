from datetime import datetime
import psutil
from PySide6.QtCore import QThread, QTimer, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHBoxLayout, QHeaderView, QInputDialog, QLabel, QMainWindow, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from podatki import readProcesses, koncajProces, zamrzniProces, nastaviPrioriteto, trenutnaPrioriteta, PRIORITETE, preberiPodrobnosti
from winapi import pomnilnik, casDelovanja, porabaGpu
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
        self.resize(1100, 700)

        self.tabela = QTableWidget(0, len(STOLPCI))
        self.tabela.setHorizontalHeaderLabels(STOLPCI)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers) #podatke samo gledamo
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows) #klik izbere celo vrstico
        self.tabela.verticalHeader().hide()
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch) #ime zapolni prazen prostor
        self.tabela.setAutoScroll(False) #da tabela ob osvežitvi ne skoči k izbrani vrstici

        self.graf = Graf()
        self.glava = QLabel()

        self.iskanje = QLineEdit()
        self.iskanje.setPlaceholderText('Išči po imenu ...')

        self.nadPragom={}
        self.prag = QSpinBox() #nad tem odstotkom CPU opozorimo
        self.prag.setRange(1, 100)
        self.prag.setValue(5)
        self.prag.setPrefix('Opozori nad ')
        self.prag.setSuffix(' % CPU')

        vrsticaIskanje = QHBoxLayout()
        vrsticaIskanje.addWidget(self.iskanje)
        vrsticaIskanje.addWidget(self.prag)

        self.podrobnosti = QPlainTextEdit()
        self.podrobnosti.setReadOnly(True)
        self.podrobnosti.setPlaceholderText('Izberi proces ...')

        sredina = QHBoxLayout()
        sredina.addWidget(self.tabela, 2) #tabela dobi dve tretjini širine
        sredina.addWidget(self.podrobnosti, 1)

        self.gumbKoncaj = QPushButton('Končaj proces')
        self.gumbKoncaj.clicked.connect(self.klikKoncaj)
        self.gumbZamrzni = QPushButton('Zamrzni / nadaljuj')
        self.gumbZamrzni.clicked.connect(self.klikZamrzni)
        self.gumbPrioriteta = QPushButton('Spremeni prioriteto')
        self.gumbPrioriteta.clicked.connect(self.klikPrioriteta)

        gumbi = QHBoxLayout() #gumbi v eni vrstici
        gumbi.addWidget(self.gumbZamrzni)
        gumbi.addWidget(self.gumbPrioriteta)
        gumbi.addWidget(self.gumbKoncaj)

        vsebina = QWidget()
        postavitev = QVBoxLayout(vsebina)
        postavitev.addWidget(self.glava)
        postavitev.addWidget(self.graf)
        postavitev.addLayout(vrsticaIskanje)
        postavitev.addLayout(sredina)
        postavitev.addLayout(gumbi)
        self.setCentralWidget(vsebina)

        self.nit = BeriProcese() #self, da nit ne izgine, ko se metoda konča
        self.nit.prebrano.connect(self.opozoriNadPragom) #pred prikazi, da barva ne zamuja
        self.nit.prebrano.connect(self.prikazi)
        self.pidPodrobnosti=-1
        self.tabela.cellClicked.connect(lambda : self.osveziPodrobnosti())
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
            if(self.nadPragom.get(proces['pid'], 0) >= 3):
                for j in range(len(STOLPCI)):
                    self.tabela.item(i, j).setBackground(QColor('#8b1e1e'))
                    self.tabela.item(i, j).setForeground(QColor('white'))
            if(pidSelected == proces['pid']):
                self.tabela.selectRow(i)
        if pidSelected not in [p['pid'] for p in procesi]: #izbrani se je končal, da ne ostane izbran drug proces
            self.tabela.setCurrentCell(-1, -1)
        self.osveziPodrobnosti()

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
        gpu = porabaGpu()
        ure, minute = casDelovanja()
        self.glava.setText(f"CPU: {cpu:.1f} %   GPU: {gpu:.1f} %   Pomnilnik: {zasedeno:.1f} / {skupno:.1f} GB ({odstotek} %)   Čas delovanja: {ure} h {minute} min")
        self.graf.dodaj(cpu, odstotek, gpu)

    def klikZamrzni(self):
        izbran = self.tabela.currentRow()
        if(izbran<0):
            QMessageBox.warning(self, "Napaka", "Izberi proces, ki ga želiš zamrzniti/nadaljevati")
            return
        pid = int(self.tabela.item(izbran, 0).text())
        napaka = zamrzniProces(pid)
        self.osvezi()
        if(napaka is not None):
            QMessageBox.warning(self, "Napaka", napaka)

    def klikPrioriteta(self):
        izbran = self.tabela.currentRow()
        if(izbran<0):
            QMessageBox.warning(self, "Napaka", "Izberi proces, ki mu želiš spremeniti prioriteto")
            return
        pid = int(self.tabela.item(izbran, 0).text())
        ime = self.tabela.item(izbran, 1).text()
        trenutna = trenutnaPrioriteta(pid)
        moznosti = list(PRIORITETE)
        zacetna = moznosti.index(trenutna) if trenutna is not None else 2 #2 je Normalna
        nova, ok = QInputDialog.getItem(self, "Spremeni prioriteto", f"Trenutna prioriteta procesa {ime} (PID {pid}): {trenutna or '—'}", moznosti, zacetna, False)
        if(ok):
            napaka = nastaviPrioriteto(pid, nova)
            self.pidPodrobnosti = -1 #da se nova prioriteta pokaže v podrobnostih
            self.osveziPodrobnosti()
            if(napaka is not None):
                QMessageBox.warning(self, "Napaka", napaka)

    def opozoriNadPragom(self, procesi):
        stevci = {} #nov slovar, da kdor pade pod prag ali se konča, izpade
        for p in procesi:
            if(p['cpu'] > self.prag.value()):
                stevci[p['pid']] = self.nadPragom.get(p['pid'], 0) + 1 #prejšnja vrednost je v starem slovarju
        self.nadPragom = stevci
        opozorila = [f"{p['ime']} ({p['cpu']:.1f} %)" for p in procesi if stevci.get(p['pid'], 0) >= 3]
        if(opozorila):
            self.statusBar().showMessage("Visoka poraba CPU: " + ", ".join(opozorila)) #ne pojavno okno, ker bi se odpiralo vsako sekundo
        else:
            self.statusBar().clearMessage()

    def osveziPodrobnosti(self):
        izbran = self.tabela.currentRow()
        pid = int(self.tabela.item(izbran, 0).text()) if izbran >= 0 else -1
        if(pid == self.pidPodrobnosti): #isti proces pustimo, ker setPlainText vrne drsnik na vrh
            return
        self.pidPodrobnosti = pid
        if(pid < 0):
            self.podrobnosti.clear()
            return
        p = preberiPodrobnosti(pid)
        if(p is None):
            self.podrobnosti.setPlainText("Podrobnosti ni mogoče prebrati")
            return
        zagon = datetime.fromtimestamp(p['zagon']).strftime('%d. %m. %Y %H:%M:%S') if p['zagon'] else '—' #System (PID 4) nima časa začetka
        self.podrobnosti.setPlainText(
            f"PID: {p['pid']}\n"
            f"PID starša: {p['ppid']}\n"
            f"Začetek: {zagon}\n"
            f"Število niti: {p['stNiti']}\n"
            f"Prioriteta: {p['prioriteta'] or '—'}\n\n"
            f"Pot:\n{p['pot'] or '—'}\n\n"
            f"Ukazna vrstica:\n{p['ukaz'] or '—'}"
        )
