import json
import subprocess
import sys
import psutil


#vrne seznam poti ali besedilo napake
def odprteDatoteke(pid):
    #ločen proces, ker open_files drži GIL in bi okno ustavil tudi iz niti
    ukaz = [sys.executable, __file__, str(pid)]
    try:
        rezultat = subprocess.run(ukaz, capture_output=True, text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
        return json.loads(rezultat.stdout)
    except subprocess.TimeoutExpired:
        return "Branje je trajalo predolgo"
    except json.JSONDecodeError: #pomožni proces ni izpisal ničesar
        return "Datotek ni mogoče prebrati"


#ta del teče v pomožnem procesu, rezultat izpiše kot json
if __name__ == "__main__":
    try:
        izpis = [d.path for d in psutil.Process(int(sys.argv[1])).open_files()]
    except psutil.NoSuchProcess:
        izpis = "Proces se je že končal"
    except psutil.AccessDenied:
        izpis = "Nimam dovoljenja za branje datotek"
    print(json.dumps(izpis))
