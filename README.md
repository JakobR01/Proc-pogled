# Nadzornik

Monitor procesov za Windows, napisan v Pythonu s PySide6. Semestrski projekt pri predmetu Operacijski sistemi (UM FERI).

![Glavno okno](posnetek.png)

## Funkcije

- tabela procesov (PID, ime, uporabnik, stanje, CPU %, pomnilnik), ki se osvežuje vsako sekundo
- razvrščanje s klikom na stolpec in iskanje po imenu
- končanje, zamrznitev in nadaljevanje procesa ter sprememba prioritete
- glava s skupno porabo CPU in pomnilnika ter časom delovanja
- graf CPU in pomnilnika za zadnjih 60 meritev
- opozorilo, ko je proces tri meritve zapored nad nastavljenim pragom CPU
- podrobnosti izbranega procesa (starš, začetek, število niti, pot, ukazna vrstica)

## Zagon

Potreben je Python 3.12 ali novejši.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Brez skrbniških pravic Windows pri sistemskih procesih ne vrne vseh podatkov. Namesto njih je prikazan znak `—`.

## Zgradba

| Datoteka | Naloga |
| --- | --- |
| `main.py` | zažene program |
| `okno.py` | glavno okno, tabela in gumbi |
| `graf.py` | graf porabe |
| `podatki.py` | branje in upravljanje procesov (`psutil`) |
| `winapi.py` | neposredni klici Windows API (`ctypes`) |
