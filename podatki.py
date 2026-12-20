import os

import psutil

#shranimo procese, da lahko izračunamo cpu in za prikaz
shranjeni={}
stanja={} #pid -> zadnje prebrano stanje
meritev=0

#vrne seznam procesov: pid, ime, uporabnik, stanje, pomnilnik, cpu
def readProcesses():
    global meritev
    podatki = ['pid','name','username','memory_info','cpu_percent']
    if(meritev % 5 == 0): #stanje je najpočasnejše, zato ga beremo le vsakič petič
        podatki.append('status')
    meritev += 1
    procesi = []
    alive = set()
    for proc in psutil.process_iter(podatki): #vrne psutil.Process
        pid = proc.info['pid']
        if(pid == 0): # drugace kaze  system idle process
            continue
        if pid not in shranjeni or proc != shranjeni[pid]: #isti pid lahko dobi nov proces
            shranjeni[pid] = proc
        if proc.info['cpu_percent'] is None:
            continue
        cpu = proc.info['cpu_percent']/psutil.cpu_count()
        alive.add(pid)
        if 'status' in proc.info:
            stanja[pid] = proc.info['status']
        proces={
            'pid': pid,
            'ime': proc.info['name'],
            'uporabnik': proc.info['username'],
            'stanje': stanja.get(pid, '—'), #nov proces ga dobi ob naslednjem branju stanja
            'pomnilnik': proc.info['memory_info'],
            'cpu': cpu
        }
        if proces['uporabnik'] is None:
            proces['uporabnik'] = '—'
        if proces['pomnilnik'] is not None:
            proces['pomnilnik'] = proces['pomnilnik'].rss / 1024 / 1024 #pretvori v MB
        procesi.append(proces)
    for pid in list(shranjeni): #list, ker med sprehodom brišemo
        if pid not in alive:
            del shranjeni[pid]
            stanja.pop(pid, None)
    return procesi



#vrne None, če uspe, drugače besedilo napake
def koncajProces(pid):
    try:
        shranjeni[pid].terminate()
        return None
    except (KeyError, psutil.NoSuchProcess):
        return "Proces se je že končal"
    except psutil.AccessDenied:
        return "Nimam dovoljenja za končanje procesa"

def zamrzniProces(pid):
    if(pid == os.getpid()): #sami sebe ne bi mogli več odmrzniti
        return "Nadzornik ne more zamrzniti samega sebe"
    try:
        proc = shranjeni[pid]
        if(proc.status() == psutil.STATUS_STOPPED): #sveže stanje, ker Windows zamrznitve šteje
            proc.resume()
        else:
            proc.suspend()
        stanja[pid] = proc.status() #da se sprememba pokaže takoj
        return None
    except (KeyError, psutil.NoSuchProcess):
        return "Proces se je že končal"
    except psutil.AccessDenied:
        return "Nimam dovoljenja za zamrznitev procesa"


PRIORITETE = {
    "Nizka": psutil.IDLE_PRIORITY_CLASS,
    "Pod normalno": psutil.BELOW_NORMAL_PRIORITY_CLASS,
    "Normalna": psutil.NORMAL_PRIORITY_CLASS,
    "Nad normalno": psutil.ABOVE_NORMAL_PRIORITY_CLASS,
    "Visoka": psutil.HIGH_PRIORITY_CLASS
}

#vrne ime trenutne prioritete ali None, če je ne moremo prebrati
def trenutnaPrioriteta(pid):
    try:
        razred = shranjeni[pid].nice()
    except (KeyError, psutil.NoSuchProcess, psutil.AccessDenied):
        return None
    for ime, vrednost in PRIORITETE.items():
        if(vrednost == razred):
            return ime
    return None


def nastaviPrioriteto(pid, prior):
    try:
        shranjeni[pid].nice(PRIORITETE[prior])
        return None
    except (KeyError, psutil.NoSuchProcess):
        return "Proces se je že končal"
    except psutil.AccessDenied:
        return "Nimam dovoljenja za nastavitev prioritete procesa"

#vrne slovar s podrobnostmi ali None, če jih ne moremo prebrati
def preberiPodrobnosti(pid):
    try:
        proc = shranjeni[pid]
        try:
            ukaz = ' '.join(proc.cmdline())
        except psutil.AccessDenied: #svoj try, da ostale podatke vseeno pokažemo
            ukaz = 'Nimam dovoljenja'
        return {
            'pid': pid,
            'ppid': proc.ppid(),
            'zagon': proc.create_time(),
            'stNiti': proc.num_threads(),
            'pot': proc.exe(),
            'ukaz': ukaz,
            'prioriteta': trenutnaPrioriteta(pid)
        }
    except (KeyError, psutil.NoSuchProcess, psutil.AccessDenied):
        return None
