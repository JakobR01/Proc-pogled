import ctypes

kernel32 = ctypes.windll.kernel32
kernel32.GetTickCount64.restype = ctypes.c_ulonglong #privzeto bi vzel 32 bitov, kar je premalo za več kot 25 dni

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


#vrne zaseden pomnilnik v GB, skupni pomnilnik v GB in zasedenost v %
def pomnilnik():
    stanje = MEMORYSTATUSEX()
    stanje.dwLength = ctypes.sizeof(MEMORYSTATUSEX) #brez velikosti klic ne uspe
    kernel32.GlobalMemoryStatusEx(ctypes.byref(stanje)) #byref poda naslov, da Windows napolni strukturo
    zasedeno = (stanje.ullTotalPhys - stanje.ullAvailPhys) / 1024**3
    skupno = stanje.ullTotalPhys / 1024**3
    return zasedeno, skupno, stanje.dwMemoryLoad


#vrne ure in minute od zagona sistema
def casDelovanja():
    minute = kernel32.GetTickCount64() // 60000 #vrne milisekunde
    return divmod(minute, 60)
