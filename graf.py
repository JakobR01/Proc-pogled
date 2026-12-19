from collections import deque
import PySide6 
import pyqtgraph as pg

pg.setConfigOptions(antialias=True) #zgladi robove črt, privzeto je zaradi hitrosti izklopljeno


class Graf(pg.PlotWidget):
    def __init__(self):
        super().__init__()
        self.setYRange(0, 100)
        self.setXRange(0, 60)
        self.setFixedHeight(200)
        self.setMouseEnabled(x=False, y=False)#da ne gre premikat
        self.addLegend()
        self.cpu = deque(maxlen=60)
        self.pomnilnik = deque(maxlen=60)

        self.krivuljaCpu = self.plot(pen=pg.mkPen('#4fc3f7', width=2), name='CPU %')
        self.krivuljaPomnilnik = self.plot(pen=pg.mkPen("#f04dff", width=2), name='Pomnilnik %')

    def dodaj(self, cpu, pomnilnik):
        self.cpu.append(cpu)
        self.pomnilnik.append(pomnilnik)
        self.krivuljaCpu.setData(list(self.cpu))
        self.krivuljaPomnilnik.setData(list(self.pomnilnik))
