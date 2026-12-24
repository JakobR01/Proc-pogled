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


pdh = ctypes.windll.pdh 
PDH_FMT_DOUBLE = 0x200 #vrednosti želimo kot decimalna števila

class VREDNOST(ctypes.Structure):
    _fields_ = [
        ("CStatus", ctypes.c_ulong),
        ("doubleValue", ctypes.c_double),
    ]

class STEVEC(ctypes.Structure):
    _fields_ = [
        ("szName", ctypes.c_wchar_p),
        ("FmtValue", VREDNOST),
    ]


poizvedba = ctypes.c_void_p()
stevecGpu = ctypes.c_void_p()
pdh.PdhOpenQueryW(None, None, ctypes.byref(poizvedba))
pdh.PdhAddEnglishCounterW(poizvedba, r"\GPU Engine(*)\Utilization Percentage", None, ctypes.byref(stevecGpu)) 


#vrne porabo najbolj obremenjenega dela GPU v %, prvi klic vrne 0
def porabaGpu():
    pdh.PdhCollectQueryData(poizvedba)
    velikost = ctypes.c_ulong(0)
    stevilo = ctypes.c_ulong(0)
    pdh.PdhGetFormattedCounterArrayW(stevecGpu, PDH_FMT_DOUBLE, ctypes.byref(velikost), ctypes.byref(stevilo), None) #prvi klic pove samo, koliko prostora rabimo
    prostor = ctypes.create_string_buffer(velikost.value)
    napaka = pdh.PdhGetFormattedCounterArrayW(stevecGpu, PDH_FMT_DOUBLE, ctypes.byref(velikost), ctypes.byref(stevilo), prostor)
    if napaka != 0:
        return 0.0
    stevci = ctypes.cast(prostor, ctypes.POINTER(STEVEC))
    vsote = {}
    for i in range(stevilo.value):
        if stevci[i].FmtValue.CStatus > 1:
            continue
        delGpu = stevci[i].szName.split("_", 2)[2]# del GPU dobimo ven
        vsote[delGpu] = vsote.get(delGpu, 0) + stevci[i].FmtValue.doubleValue
    return min(max(vsote.values(), default=0.0), 100.0)
