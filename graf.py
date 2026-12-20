from collections import deque
import PySide6 
import pyqtgraph as pg
from slog import PLOSCA, ROB, SIVA, MODRA, VIJOLICNA, ORANZNA

pg.setConfigOptions(antialias=True) #zgladi robove črt, privzeto je zaradi hitrosti izklopljeno


class Graf(pg.PlotWidget):
    def __init__(self):
        super().__init__()
        self.setBackground(PLOSCA)
        self.setYRange(0, 100)
        self.setXRange(-59, 0, padding=0)
        self.setFixedHeight(200)
        self.setMouseEnabled(x=False, y=False)#da ne gre premikat
        self.hideButtons()
        self.setMenuEnabled(False)
        self.showGrid(x=False, y=True, alpha=0.15)
        self.getAxis('left').setTicks([[(i, f'{i} %') for i in (0, 25, 50, 75, 100)]])
        self.getAxis('bottom').setTicks([[(-i, f'{i} s') for i in (50, 40, 30, 20, 10)]])
        for os in ('left', 'bottom'):
            self.getAxis(os).setPen(ROB)
            self.getAxis(os).setTextPen(SIVA)
        legenda = self.addLegend(offset=(10, 5), colCount=3, labelTextColor=SIVA)
        self.cpu = deque(maxlen=60)
        self.pomnilnik = deque(maxlen=60)
        self.gpu = deque(maxlen=60)

        self.krivuljaCpu = self.plot(pen=pg.mkPen(MODRA, width=2), fillLevel=0, brush=MODRA + '30')
        legenda.addItem(pg.PlotDataItem(pen=pg.mkPen(MODRA, width=2)), 'CPU %') #posebej, da v legendi ni trikotnika zaradi polnila
        self.krivuljaPomnilnik = self.plot(pen=pg.mkPen(VIJOLICNA, width=2), name='Pomnilnik %')
        self.krivuljaGpu = self.plot(pen=pg.mkPen(ORANZNA, width=2), name='GPU %')

    def dodaj(self, cpu, pomnilnik, gpu):
        self.cpu.append(cpu)
        self.pomnilnik.append(pomnilnik)
        self.gpu.append(gpu)
        x = list(range(1 - len(self.cpu), 1)) #zadnja meritev je pri 0, starejše so levo
        self.krivuljaCpu.setData(x, list(self.cpu))
        self.krivuljaPomnilnik.setData(x, list(self.pomnilnik))
        self.krivuljaGpu.setData(x, list(self.gpu))
