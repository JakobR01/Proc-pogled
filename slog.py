#barve so na enem mestu, da se okno in graf ujemata
OZADJE = '#16181d'
PLOSCA = '#1e2128'
ROB = '#2e323c'
BESEDILO = '#e4e6eb'
SIVA = '#8b919e'
MODRA = '#4fa3ff'
VIJOLICNA = '#b98cff'
ORANZNA = '#ffb454'
RDECA = '#e5534b'

SLOG = f'''
QWidget {{ background: {OZADJE}; color: {BESEDILO}; font-family: "Segoe UI"; font-size: 10pt; }}
QMainWindow > QWidget > QLabel {{ font-size: 12pt; font-weight: 600; padding: 4px 2px; }}

QLineEdit, QPlainTextEdit, QTableWidget {{
    background: {PLOSCA}; border: 1px solid {ROB}; border-radius: 6px;
}}
QLineEdit {{ padding: 6px 10px; }}
QSpinBox {{ min-height: 30px; }}
QLineEdit:focus {{ border-color: {MODRA}; }}
QPlainTextEdit {{ padding: 6px; }}

QTableWidget {{ qproperty-showGrid: false; outline: none; selection-background-color: #2b4a73; selection-color: white; }}
QHeaderView {{ background: {PLOSCA}; qproperty-defaultAlignment: AlignLeft; }}
QHeaderView::section {{
    background: {PLOSCA}; color: {SIVA}; border: none; border-bottom: 1px solid {ROB};
    padding: 7px 3px; font-weight: 600;
}}
QHeaderView::section:hover {{ color: {BESEDILO}; }}

QPushButton {{
    background: {PLOSCA}; border: 1px solid {ROB}; border-radius: 6px; padding: 8px 16px;
}}
QPushButton:hover {{ background: #2a2e38; border-color: {SIVA}; }}
QPushButton:pressed {{ background: {ROB}; }}
QPushButton[text="Končaj proces"] {{ color: {RDECA}; border-color: {RDECA}; }}
QPushButton[text="Končaj proces"]:hover {{ background: {RDECA}; color: white; }}

QScrollBar {{ background: transparent; border: none; }}
QScrollBar:vertical {{ width: 10px; }}
QScrollBar:horizontal {{ height: 10px; }}
QScrollBar::handle {{ background: #454b58; border-radius: 4px; margin: 1px; min-height: 30px; min-width: 30px; }}
QScrollBar::handle:hover {{ background: {SIVA}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QStatusBar {{ color: {RDECA}; }}
'''
