"""Guitar Desk desktop interface. Audio runs independently of the Qt event loop."""
import json
import math
import os
import sys
import time
from pathlib import Path

import sounddevice as sd
from PySide6.QtCore import QPointF, QProcess, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractSlider, QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFrame,
    QGridLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QScrollArea,
    QSizePolicy, QSlider, QStackedWidget, QTabBar, QVBoxLayout, QWidget,
)

from audio_engine import AudioEngine
from tones import DEFAULT, GROUPS, LIBRARIES, PRESETS, tone_tooltip

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("GUITAR_DESK_DATA", ROOT))
LAST = DATA / "last-tone.json"
LIBRARY = DATA / "personal-tones.json"
MONITOR_PREFS = DATA / "monitor-settings.json"
SPECS = {item[0]:item for group in GROUPS.values() for item in group}

STYLE = """
QMainWindow, QDialog { background: #f5f5ee; }
QWidget { font-family: 'Segoe UI'; font-size: 13px; color: #203c32; }
QLabel { background: transparent; }
QFrame#rail { background: #193e36; border-radius: 16px; }
QLabel#railTitle { color: #f3f4df; font-size: 22px; font-weight: 600; }
QLabel#title { color: #153c32; font-size: 31px; font-weight: 650; }
QLabel#sub { color: #596b60; font-size: 13px; }
QLabel#brand { font-size: 21px; font-weight: 650; color: #163f34; }
QFrame#card, QFrame#routing { background: #fffffb; border: 1px solid #d9dfd3; border-radius: 12px; }
QLabel#controlName { font-weight: 600; font-size: 14px; }
QLabel#readout { font-family: 'Consolas'; font-size: 13px; color: #366654; }
QPushButton { border: 1px solid #cbd5c9; border-radius: 7px; padding: 7px 12px; background: #fffffb; font-weight: 600; }
QPushButton:hover { background: #e7eee0; border-color: #9cae9b; }
QPushButton:checked { color: #fff; background: #376956; border-color: #376956; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus { border: 2px solid #4c907a; }
QPushButton#transport { background: #254e40; color: #fff; border: none; padding: 9px 18px; }
QPushButton#transport:hover { background: #376956; }
QPushButton#railSave { color: #e3ecdb; background: #285045; border: 1px solid #507163; }
QPushButton#railSave:hover { background: #376956; }
QListWidget { color: #e9f1e0; background: transparent; border: none; outline: none; }
QListWidget::item { padding: 7px 10px; margin: 1px 0; border-radius: 7px; }
QListWidget::item:hover { background: #285246; }
QListWidget::item:selected { background: #c5ddad; color: #193c32; font-weight: 600; }
QListWidget:focus::item:selected { border: 1px solid #eff5db; }
QTabBar::tab { background: #e5e9df; color: #4f6156; padding: 7px 18px; margin-right: 4px; border-radius: 6px; }
QTabBar::tab:selected { background: #305c4c; color: white; }
QTabBar::tab:hover:!selected { background: #d7e1d2; }
QTabBar#instruments::tab { background: #285045; color: #e3ecdb; padding: 6px 10px; }
QTabBar#instruments::tab:selected { background: #c5ddad; color: #193c32; font-weight: 600; }
QComboBox, QLineEdit { padding: 6px 8px; background: #fff; border: 1px solid #cbd5c9; border-radius: 6px; }
QComboBox QAbstractItemView { color: #223e33; background: #fff; selection-background-color: #d6e4cb; selection-color: #203c32; }
QSlider::groove:horizontal { background: #dce4d7; height: 5px; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #5f9279; border-radius: 2px; }
QSlider::handle:horizontal { background: #315f4d; width: 16px; margin: -6px 0; border-radius: 8px; }
QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 3px 0; border: none; }
QScrollBar::handle:vertical { background: #859c8c; border-radius: 3px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; border: none; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 22px; border: none; }
QToolTip { background: #173d32; color: #f7faee; padding: 6px; border: 1px solid #587664; }
"""


def read_data(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data,dict) else {}
    except (OSError, ValueError):
        return {}


def write_data(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data,indent=2),encoding="utf-8")
    os.replace(temp,path)


def validate(data):
    result = DEFAULT.copy()
    for name, (_, lo, hi, *_) in SPECS.items():
        try:
            value = float(data.get(name,DEFAULT[name]))
            if math.isfinite(value):
                result[name] = round(min(hi,max(lo,value)),1)
        except (TypeError, ValueError):
            pass
    return result


def label(text, role=None):
    widget = QLabel(text)
    if role:
        widget.setObjectName(role)
    return widget


def button(text, help_text, handler, role=None):
    widget = QPushButton(text)
    if role:
        widget.setObjectName(role)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setToolTip(help_text)
    widget.clicked.connect(handler)
    return widget


class Dial(QAbstractSlider):
    """Scalable, keyboard-accessible rotary slider with pointer drag and fine increments."""
    def __init__(self, spec):
        super().__init__()
        name,lo,hi,initial,unit,help_text=spec
        self.spec = spec
        self.setRange(round(lo*10),round(hi*10))
        self.setSingleStep(10 if unit in ("ms","%") else 1)
        self.setPageStep(max(10,(self.maximum()-self.minimum())//10))
        self.setValue(round(initial*10))
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.SizeVerCursor)
        self.setAccessibleName(name)
        self.setAccessibleDescription(help_text)
        self.setToolTip(help_text+"\nDrag vertically to adjust. Shift-drag for fine control. Double-click to reset.")
        self.setMinimumSize(56,60)
        self.setMaximumHeight(90)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
        self.drag_start=None

    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        side=min(self.width(),self.height(),88)
        p.translate(self.width()/2,self.height()/2)
        p.scale(side/90,side/90)
        fraction=(self.value()-self.minimum())/(self.maximum()-self.minimum())
        ring=QRectF(-33,-33,66,66)
        pen=QPen(QColor("#dce3d8"),3.8,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(ring,225*16,-270*16)
        pen.setColor(QColor("#509279"))
        p.setPen(pen)
        p.drawArc(ring,225*16,round(-270*16*fraction))
        for i in range(11):
            ang=math.radians(225-i*27)
            dx,dy=math.cos(ang),-math.sin(ang)
            p.setPen(QPen(QColor("#8ba294"),1.15))
            p.drawLine(QPointF(38*dx,38*dy),QPointF(40.8*dx,40.8*dy))
        grad=QLinearGradient(-20,-26,17,28)
        grad.setColorAt(0,QColor("#46665a"))
        grad.setColorAt(.55,QColor("#2b4b3f"))
        grad.setColorAt(1,QColor("#173c32"))
        p.setBrush(grad)
        p.setPen(QPen(QColor("#193e32"),1))
        p.drawEllipse(QRectF(-26,-26,52,52))
        ang=math.radians(225-270*fraction)
        dx,dy=math.cos(ang),-math.sin(ang)
        p.setPen(QPen(QColor("#deebc0"),3.2,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
        p.drawLine(QPointF(13*dx,13*dy),QPointF(21*dx,21*dy))
        if self.hasFocus():
            p.setPen(QPen(QColor("#317365"),1,Qt.PenStyle.DotLine))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(-43,-43,86,86))
        p.end()

    def mousePressEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self.setFocus()
            self.drag_start=(e.globalPosition().y(),self.value())

    def mouseMoveEvent(self,e):
        if self.drag_start:
            y,base=self.drag_start
            span=800 if e.modifiers() & Qt.KeyboardModifier.ShiftModifier else 180
            self.setValue(round(base+(y-e.globalPosition().y())*(self.maximum()-self.minimum())/span))

    def mouseReleaseEvent(self,e):
        self.drag_start=None

    def mouseDoubleClickEvent(self,e):
        self.setValue(round(self.spec[3]*10))
        self.drag_start=None

    def wheelEvent(self,e):
        self.setValue(self.value()+round(e.angleDelta().y()/120)*self.singleStep())
        e.accept()


class SignalMeter(QWidget):
    def __init__(self):
        super().__init__()
        self.db=-100
        self.hold=-100
        self.setMinimumSize(120,14)
        self.setMaximumHeight(18)
        self.setToolTip("Incoming peak level before all effects. Compression, Master and Quiet detail cannot change this reading.")
        self.setAccessibleName("Line input level")

    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        space=2
        count=30
        width=(self.width()-(count-1)*space)/count
        for i in range(count):
            level=-60+2*i
            on=self.db>=level or (self.hold>-60 and level<=self.hold<level+2)
            c=("#548b70" if i<24 else "#c78b42" if i<28 else "#c45f4e") if on else "#e1e7dc"
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(c))
            p.drawRoundedRect(QRectF(i*(width+space),3,width,self.height()-6),1.6,1.6)
        p.end()


class Studio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon(str(ROOT / "guitar-desk.ico")))
        self.setWindowTitle("Guitar Desk")
        self.monitor_prefs=read_data(MONITOR_PREFS)
        instrument = "Bass" if self.monitor_prefs.get("instrument") == "Bass" else "Guitar"
        self.read_instrument(instrument)
        self.engine=AudioEngine(self.current.copy())
        self.dials={}
        self.rows={}
        self.loading=False
        self.input_db=-120
        self.output_db=-120
        self.held_until=0
        self.peak_until=0
        self.preset_name=None
        self.base=None
        self.stream_requested=False
        self.last_error=""
        base=QWidget()
        self.setCentralWidget(base)
        layout=QVBoxLayout(base)
        layout.setContentsMargins(20,13,20,15)
        layout.setSpacing(12)

        top=QHBoxLayout()
        icon=QLabel()
        icon.setPixmap(self.windowIcon().pixmap(QSize(34,34)))
        top.addWidget(icon)
        top.addWidget(label("Guitar Desk","brand"))
        top.addStretch()
        self.status=label("Stopped","sub")
        top.addWidget(self.status)
        self.transport=button("Start monitoring","Hear the guitar through the selected output.",self.toggle,"transport")
        top.addSpacing(5)
        top.addWidget(self.transport)
        layout.addLayout(top)

        body=QHBoxLayout()
        body.setSpacing(18)
        layout.addLayout(body,1)
        rail=QFrame()
        rail.setObjectName("rail")
        rail.setFixedWidth(205)
        body.addWidget(rail)
        left=QVBoxLayout(rail)
        left.setContentsMargins(14,18,14,14)
        left.setSpacing(8)
        left.addWidget(label("Tone library","railTitle"))
        self.instrument_tabs = QTabBar()
        self.instrument_tabs.setObjectName("instruments")
        self.instrument_tabs.setDrawBase(False)
        self.instrument_tabs.setAccessibleName("Instrument library")
        for name in LIBRARIES:
            self.instrument_tabs.addTab(name)
        self.instrument_tabs.setCurrentIndex(list(LIBRARIES).index(instrument))
        self.instrument_tabs.currentChanged.connect(self.switch_instrument)
        left.addWidget(self.instrument_tabs)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Find a tone…")
        self.search.setAccessibleName("Find a tone")
        self.search.setClearButtonEnabled(True)
        left.addWidget(self.search)
        self.active_family = None
        self.back_to_groups = button("‹  Tone groups", "Browse groups for this instrument.", self.show_groups, "railSave")
        left.addWidget(self.back_to_groups)
        self.group_list = QListWidget()
        self.group_list.setAccessibleName("Tone groups")
        self.group_list.itemClicked.connect(self.open_group)
        self.group_list.itemActivated.connect(self.open_group)
        left.addWidget(self.group_list,1)
        self.selection=QListWidget()
        self.selection.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.search.textChanged.connect(self.filter_library)
        self.selection.currentItemChanged.connect(self.select)
        self.selection.itemClicked.connect(lambda item: self.select(item,None) if self.dry.isChecked() else None)
        self.selection.setAccessibleName("Tone presets")
        left.addWidget(self.selection,1)
        self.no_matches = label("No matching tones","railSave")
        self.no_matches.setStyleSheet("color: #e3ecdb")
        left.addWidget(self.no_matches)
        left.addWidget(button("Save tone as…","Save the current knob settings to your personal library.",self.save_tone,"railSave"))

        edit=QVBoxLayout()
        edit.setSpacing(7)
        body.addLayout(edit,1)
        title_row=QHBoxLayout()
        self.title=label("Custom tone","title")
        title_row.addWidget(self.title,1)
        self.dry=button("Amp direct","Hear the amp through Line In with only Master volume. Click again to return to your tone.",self.publish)
        self.dry.setCheckable(True)
        self.dry.setChecked(self.monitor_prefs.get("amp_direct",True) is True)
        title_row.addWidget(self.dry)
        edit.addLayout(title_row)
        self.description=label("","sub")
        self.description.setWordWrap(True)
        edit.addWidget(self.description)
        self.tabs=QTabBar()
        self.tabs.setExpanding(False)
        self.tabs.setDrawBase(False)
        edit.addWidget(self.tabs)
        self.stack=QStackedWidget()
        edit.addWidget(self.stack,1)
        for group, specs in GROUPS.items():
            specs=[s for s in specs if s[0]!="Master"]
            self.tabs.addTab(group)
            self.tabs.setTabToolTip(self.tabs.count()-1,", ".join(s[0] for s in specs))
            scroll=QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            container=QWidget()
            container.setObjectName("dialsContainer")
            container.setStyleSheet("QWidget#dialsContainer { background: #f5f5ee; }")
            grid=QGridLayout(container)
            grid.setContentsMargins(0,2,5,2)
            grid.setSpacing(8)
            for index,spec in enumerate(specs):
                card=QFrame()
                card.setObjectName("card")
                v=QVBoxLayout(card)
                v.setContentsMargins(8,6,8,7)
                v.setSpacing(0)
                name,lo,hi,initial,unit,help_text=spec
                title=label(name,"controlName")
                title.setAlignment(Qt.AlignmentFlag.AlignCenter)
                title.setToolTip(help_text)
                v.addWidget(title)
                dial=Dial(spec)
                v.addWidget(dial,1)
                read=label("","readout")
                read.setAlignment(Qt.AlignmentFlag.AlignCenter)
                read.setToolTip(help_text)
                v.addWidget(read)
                self.dials[name]=(dial,read)
                dial.valueChanged.connect(lambda val,n=name:self.change(n,val))
                grid.addWidget(card,index//3,index%3)
            for col in range(3):
                grid.setColumnStretch(col,1)
            for row in range((len(specs)+2)//3):
                grid.setRowStretch(row,1)
            scroll.setWidget(container)
            self.stack.addWidget(scroll)
        self.tabs.currentChanged.connect(self.stack.setCurrentIndex)
        master_card=QFrame()
        master_card.setObjectName("card")
        master_row=QHBoxLayout(master_card)
        master_row.setContentsMargins(15,8,15,8)
        master_row.addWidget(label("Master","controlName"))
        self.master=QSlider(Qt.Orientation.Horizontal)
        self.master.setRange(-480,0)
        self.master.setSingleStep(5)
        self.master.setAccessibleName("Master output volume")
        self.master.setToolTip(SPECS["Master"][-1])
        self.master.valueChanged.connect(lambda val:self.change("Master",val))
        master_row.addWidget(self.master,1)
        self.master_level=label("","readout")
        self.master_level.setMinimumWidth(52)
        master_row.addWidget(self.master_level)
        detail_title=label("Quiet detail","controlName")
        master_row.addSpacing(6)
        master_row.addWidget(detail_title)
        detail_help="Lift quiet string sounds when playing a processed tone. Amp direct bypasses this control. Higher settings also lift background sound. Turn fully down to compare."
        detail_title.setToolTip(detail_help)
        self.detail=QSlider(Qt.Orientation.Horizontal)
        self.detail.setRange(0,18)
        self.detail.setAccessibleName("Headphone quiet detail")
        self.detail.setToolTip(detail_help)
        try:
            self.detail.setValue(round(float(self.monitor_prefs.get("quiet_detail_db",9))))
        except (TypeError, ValueError, OverflowError):
            self.detail.setValue(0)
        self.detail_level=label("","readout")
        self.detail_level.setMinimumWidth(50)
        self.detail.valueChanged.connect(self.update_detail)
        master_row.addWidget(self.detail,1)
        master_row.addWidget(self.detail_level)
        self.smooth_input = QCheckBox("Smooth input jumps")
        self.smooth_input.setToolTip("Soften large Line In peaks before the tone effects. Quiet notes keep their level. Amp direct bypasses this control.")
        self.smooth_input.setChecked(self.monitor_prefs.get("smooth_input") is True)
        self.smooth_input.toggled.connect(self.publish)
        master_row.addWidget(self.smooth_input)
        edit.addWidget(master_card)

        route=QFrame()
        route.setObjectName("routing")
        layout.addWidget(route)
        grid=QGridLayout(route)
        grid.setContentsMargins(13,9,13,9)
        grid.setHorizontalSpacing(15)
        grid.setVerticalSpacing(4)
        self.ports=[]
        for col,name in enumerate(("Instrument input","Headphone output")):
            grid.addWidget(label(name,"controlName"),0,col)
            combo=QComboBox()
            combo.setAccessibleName(name)
            combo.setToolTip("Choose the Windows audio endpoint for "+name.lower()+".")
            combo.setPlaceholderText("Choose a device…")
            combo.setMinimumWidth(130)
            combo.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Fixed)
            combo.activated.connect(lambda _,column=col:self.route_changed(column))
            grid.addWidget(combo,1,col)
            self.ports.append(combo)
            grid.setColumnStretch(col,3)
        meter_heading=QHBoxLayout()
        meter_heading.addWidget(label("Input peak","controlName"))
        meter_heading.addStretch()
        self.peak_text=label("Quiet","sub")
        meter_heading.addWidget(self.peak_text)
        grid.addLayout(meter_heading,0,2)
        self.meter=SignalMeter()
        self.peak_text.setToolTip(self.meter.toolTip())
        grid.addWidget(self.meter,1,2)
        grid.setColumnStretch(2,2)
        grid.addWidget(button("Signal check","Find clipping, quiet-note loss and the source of monitoring delay.",self.signal_check),1,3)
        send_row=QHBoxLayout()
        send_row.setSpacing(8)
        self.send_button=button("Discord send · Off","Send the final Guitar Desk headphone mix to Wave Link SFX, including effects, Quiet detail, and Master volume.",self.toggle_send)
        self.send_button.setCheckable(True)
        self.send_button.setEnabled(False)
        send_row.addWidget(self.send_button)
        send_level = QComboBox()
        send_level.setAccessibleName("Discord guitar level")
        send_level.setToolTip("Raise the guitar level for listeners. 0 dB matches the headphones. Higher levels soften loud peaks.")
        for db in range(0, 19, 3):
            send_level.addItem(f"Send {db:+d} dB", db)
        selected = send_level.findData(self.monitor_prefs.get("send_gain_db", 6))
        send_level.setCurrentIndex(selected if selected >= 0 else 2)
        def apply_send_level():
            db = send_level.currentData()
            self.engine.wave.gain = 10 ** (db / 20)
            self.monitor_prefs["send_gain_db"] = db
        apply_send_level()
        send_level.currentIndexChanged.connect(apply_send_level)
        send_row.addWidget(send_level)
        self.send_note=label("","sub")
        self.send_note.setWordWrap(True)
        send_row.addWidget(self.send_note,1)
        send_row.addWidget(button("Rescan devices","Refresh audio devices after plugging in a headset. Any active Discord send will switch off.",self.rescan_devices))
        self.update_button = button("Check for updates", "Download the latest Guitar Desk from GitHub. You can keep playing during the update.", self.check_updates)
        send_row.addWidget(self.update_button)
        grid.addLayout(send_row,2,0,1,4)
        self.feedback=label("","sub")
        self.feedback.setWordWrap(True)
        grid.addWidget(self.feedback,3,0,1,4)
        self.populate_devices()
        self.fill_library()
        self.load(self.current)
        self.update_detail(self.detail.value())
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(80)
        self.resize(960,660)
        self.setMinimumSize(720,500)
        if all(c.currentIndex()>=0 for c in self.ports):
            QTimer.singleShot(0,self.start)

    def read_instrument(self, name):
        self.instrument = name
        self.last_path = LAST if name == "Guitar" else DATA / "last-bass-tone.json"
        self.library_path = LIBRARY if name == "Guitar" else DATA / "personal-bass-tones.json"
        self.current = validate(read_data(self.last_path))
        self.custom = {k:validate(v) for k,v in read_data(self.library_path).items() if isinstance(v,dict)}
        if self.last_path.is_file() and not self.library_path.exists() and self.current != DEFAULT:
            self.custom["Previous session"] = self.current.copy()
            write_data(self.library_path, self.custom)
            self.current = DEFAULT.copy()
        elif not self.library_path.exists():
            write_data(self.library_path, self.custom)

    def switch_instrument(self, index):
        name = self.instrument_tabs.tabText(index)
        master = self.current["Master"]
        write_data(self.last_path, self.current)
        self.read_instrument(name)
        self.monitor_prefs["instrument"] = name
        self.active_family = None
        self.search.clear()
        self.fill_library()
        self.load(self.current | {"Master": master})

    def fill_library(self):
        self.selection.blockSignals(True)
        self.selection.clear()
        self.rows.clear()
        self.group_list.clear()
        sections = [(family, "factory", names) for family, names in LIBRARIES[self.instrument].items()]
        if self.custom:
            sections.insert(0, ("My tones", "user", self.custom))
        for family, origin, names in sections:
            group = QListWidgetItem(f"{family}  ({len(names)})")
            group.setData(Qt.ItemDataRole.UserRole, family)
            self.group_list.addItem(group)
            heading=QListWidgetItem(family)
            heading.setData(Qt.ItemDataRole.UserRole + 1, family)
            heading.setFlags(Qt.ItemFlag.NoItemFlags)
            heading.setForeground(QColor("#bcd1c2"))
            font=heading.font()
            font.setPointSize(9)
            heading.setFont(font)
            self.selection.addItem(heading)
            for name in sorted(names, key=str.casefold):
                entry=QListWidgetItem(name)
                entry.setData(Qt.ItemDataRole.UserRole,(origin,name))
                entry.setData(Qt.ItemDataRole.UserRole + 1, family)
                entry.setToolTip(tone_tooltip(self.instrument, name, origin == "factory"))
                self.selection.addItem(entry)
                self.rows[origin,name]=entry
        self.selection.blockSignals(False)
        self.filter_library()

    def show_groups(self):
        self.active_family = None
        self.search.clear()
        self.filter_library()
        self.group_list.setFocus()

    def open_group(self, item):
        self.active_family = item.data(Qt.ItemDataRole.UserRole)
        self.filter_library()
        self.back_to_groups.setFocus()

    def filter_library(self):
        words=self.search.text().casefold().split()
        family=None if words else self.active_family
        browsing=not words and family is None
        self.group_list.setVisible(browsing)
        self.selection.setVisible(not browsing)
        self.back_to_groups.setVisible(not browsing)
        visible_families=set()
        for (origin, name), item in self.rows.items():
            group=item.data(Qt.ItemDataRole.UserRole + 1)
            haystack=f"{name} {group} {item.toolTip()}".casefold()
            visible=(not family or family==group) and all(word in haystack for word in words)
            item.setHidden(not visible)
            if visible:
                visible_families.add(group)
        for row in range(self.selection.count()):
            item=self.selection.item(row)
            if item.data(Qt.ItemDataRole.UserRole) is None:
                item.setHidden(item.text() not in visible_families)
        self.no_matches.setVisible(not browsing and not visible_families)

    def select(self,item,previous):
        if item and (key:=item.data(Qt.ItemDataRole.UserRole)):
            kind,name=key
            values=DEFAULT|PRESETS[name][1] if kind=="factory" else self.custom[name]
            self.dry.setChecked(False)
            self.load(values | {"Master":self.current["Master"]},(kind,name))

    def load(self,values,key=None):
        self.loading=True
        self.current=validate(values)
        if key is None:
            for k in self.rows:
                vals=(DEFAULT|PRESETS[k[1]][1]) if k[0]=="factory" else self.custom[k[1]]
                if self.current==(validate(vals) | {"Master": self.current["Master"]}):
                    key=k
                    break
        self.preset_name=key
        self.base=self.current.copy()
        self.selection.blockSignals(True)
        self.selection.setCurrentItem(self.rows.get(key))
        self.selection.blockSignals(False)
        for n,(dial,read) in self.dials.items():
            dial.setValue(round(self.current[n]*10))
            self.update_readout(n)
        self.master.setValue(round(self.current["Master"]*10))
        self.update_readout("Master")
        self.loading=False
        self.publish()

    def change(self,name,value):
        if self.loading:
            return
        self.current[name]=value/10
        self.update_readout(name)
        self.publish()

    def update_readout(self,name):
        read=self.master_level if name=="Master" else self.dials[name][1]
        unit=SPECS[name][4]
        value=self.current[name]
        prefix="+" if value>0 and unit=="dB" else ""
        read.setText(f"{prefix}{value:g}{'' if unit==':1' else ' '}{unit}")

    def publish(self):
        smooth = self.smooth_input.isChecked()
        self.monitor_prefs["smooth_input"] = smooth
        self.smooth_input.setEnabled(not self.dry.isChecked())
        self.engine.settings={**self.current,"Bypass":self.dry.isChecked(),"Instrument":self.instrument,"Smooth input":smooth}
        key=self.preset_name
        title=key[1] if key else "Custom tone"
        desc=PRESETS[key[1]][0] if key and key[0]=="factory" else "Personal settings"
        if self.current!=(self.base | {"Master": self.current["Master"]}):
            title+=" · edited"
        direct = self.dry.isChecked()
        self.monitor_prefs["amp_direct"] = direct
        self.title.setText("Amp direct" if direct else title)
        self.detail.setEnabled(not direct)
        self.detail_level.setText("Bypassed" if direct else (f"+{self.detail.value()} dB" if self.detail.value() else "Off"))
        if direct:
            desc = "Line In with Master volume only. Select a tone to hear effects."
        self.description.setText(desc)
        tip = self.rows[key].toolTip() if key in self.rows else ""
        self.title.setToolTip(tip if not direct else "")
        self.description.setToolTip(tip if not direct else "")
        self.stack.setEnabled(not self.dry.isChecked())

    def save_tone(self):
        name,ok=QInputDialog.getText(self,"Save tone","Tone name",text=self.preset_name[1] if self.preset_name and self.preset_name[0]=="user" else "")
        if not ok or not name.strip():
            return
        name=name.strip()[:70]
        if name in self.custom and QMessageBox.question(self,"Replace tone?",f"Replace your saved “{name}” settings?")!=QMessageBox.StandardButton.Yes:
            return
        updated=self.custom|{name:self.current.copy()}
        try:
            write_data(self.library_path,updated)
        except OSError as e:
            QMessageBox.warning(self,"Could not save tone",str(e))
            return
        self.custom=updated
        self.search.clear()
        self.fill_library()
        self.active_family="My tones"
        self.filter_library()
        self.load(self.current,("user",name))

    def update_detail(self,value):
        self.detail_level.setText(f"+{value} dB" if value else "Off")
        self.engine.set_quiet_detail(value)
        self.monitor_prefs["quiet_detail_db"]=value
        if self.dry.isChecked():
            self.publish()

    def check_updates(self):
        uv = Path(os.environ["LOCALAPPDATA"]) / "GuitarDesk/tools/uv.exe"
        if not uv.exists():
            setup = ROOT / "dist/GuitarDeskSetup.exe"
            if setup.is_file():
                os.startfile(setup)
            else:
                QMessageBox.information(self, "Guitar Desk updates", "Run GuitarDeskSetup.exe to enable updates on this computer.")
            return
        self.update_button.setEnabled(False)
        self.update_button.setText("Updating…")
        self.updater = QProcess(self)
        self.updater.finished.connect(self.update_finished)
        self.updater.errorOccurred.connect(self.update_error)
        self.updater.start(str(uv), ["run", "--no-project", "--managed-python", "--python", "3.14.6", str(ROOT / "packaging/manage.py"), str(uv)])

    def update_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.update_button.setEnabled(True)
            self.update_button.setText("Check for updates")
            QMessageBox.warning(self, "Guitar Desk updates", self.updater.errorString())

    def update_finished(self, code, status):
        self.update_button.setEnabled(True)
        self.update_button.setText("Check for updates")
        if code == 0 and status == QProcess.ExitStatus.NormalExit:
            message = bytes(self.updater.readAllStandardOutput()).decode(errors="replace").strip()
            QMessageBox.information(self, "Guitar Desk updates", message)
        else:
            error = bytes(self.updater.readAllStandardError()).decode(errors="replace").strip()
            QMessageBox.warning(self, "Guitar Desk updates", "The update could not finish.\n" + error[-600:])

    def set_send_state(self,active,message=""):
        self.send_button.setChecked(active)
        self.send_button.setText("Discord send · On" if active else "Discord send · Off")
        self.send_note.setText(message)

    def confirm_first_send(self):
        choice = QMessageBox.question(
            self, "Discord guitar send", "Send your guitar to Wave Link SFX?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        return choice == QMessageBox.StandardButton.Yes

    def toggle_send(self,checked):
        if not checked:
            self.engine.stop_send()
            self.set_send_state(False)
            return
        self.set_send_state(False)
        if not self.monitor_prefs.get("send_setup_seen") and not self.confirm_first_send():
            return
        try:
            self.engine.start_send()
            if not self.engine.send_active:
                raise RuntimeError(self.engine.send_error or "Wave Link did not open the send.")
        except Exception as exc:
            self.set_send_state(False,str(exc))
            return
        self.monitor_prefs["send_setup_seen"]=True
        self.set_send_state(True,"Sending the headphone mix to Wave Link SFX.")

    def signal_check(self):
        dlg=QDialog(self)
        dlg.setWindowTitle("Signal check")
        v=QVBoxLayout(dlg)
        v.setContentsMargins(22,18,22,18)
        v.setSpacing(10)
        levels=label("","readout")
        v.addWidget(levels)
        def update_levels():
            def value(db):
                return f"{db:.0f} dBFS" if db>-90 else "quiet"
            levels.setText(f"Line In   {value(self.input_db)}     Headphones   {value(self.output_db)}")
        update_levels()
        timer=QTimer(dlg)
        timer.timeout.connect(update_levels)
        timer.start(100)
        for title,desc in [
            ("1   Set the input level","Strum your hardest chord. Aim for peaks between −12 and −6 dBFS. If Line In hits its ceiling, lower the level feeding the jack. On this Realtek input, Windows recording volume can hide clipping that has already happened. Master controls the final mix going to headphones and any active Discord send."),
            ("2   Compare a quiet pluck","Turn on Amp direct and pluck softly. If the input meter stays quiet, compare with wired headphones directly in the Fender and check Line In processing. If the meter follows the note but the headset cuts out, compare another headphone output."),
            ("3   Check playback latency","The live readout estimates driver buffering from Line In to the output. A wireless headset can add time beyond this figure. A wired output provides a useful comparison.")]:
            v.addWidget(label(title,"controlName"))
            body=label(desc,"sub")
            body.setWordWrap(True)
            v.addWidget(body)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dlg.reject)
        v.addWidget(buttons)
        dlg.resize(455,310)
        dlg.exec()
        timer.stop()
        dlg.deleteLater()

    def populate_devices(self):
        devices=sd.query_devices()
        api=next((i for i,a in enumerate(sd.query_hostapis()) if a["name"]=="Windows WASAPI"),None)
        defaults=(("Line (Realtek",),("Kraken V4 USB - Game","Kraken V4 - Game"))
        for combo,kind,matches in zip(self.ports,("input","output"),defaults):
            combo.clear()
            for index,device in enumerate(devices):
                if device["hostapi"]==api and device[f"max_{kind}_channels"]:
                    combo.addItem(device["name"],index)
            saved=self.monitor_prefs.get(f"{kind}_device")
            if isinstance(saved,str) and saved:
                selected=combo.findText(saved)
            else:
                selected=next((i for match in matches for i in range(combo.count())
                               if match in combo.itemText(i)),-1)
            combo.setCurrentIndex(selected)

    def rescan_devices(self):
        resume=self.stream_requested
        self.stop()
        try:
            # PortAudio snapshots WASAPI endpoints at initialization. All streams
            # owned by this process must be closed before refreshing that snapshot.
            if sd._initialized:
                sd._terminate()
            sd._initialize()
            self.populate_devices()
        except Exception as exc:
            for combo in self.ports:
                combo.clear()
            self.last_error=f"Device rescan failed: {exc}"
            self.feedback.setText(self.last_error)
            return
        self.last_error=""
        if resume:
            self.start()
        elif any(combo.currentIndex()<0 for combo in self.ports):
            self.feedback.setText("Choose an available input and headphone output.")

    def route_changed(self,column):
        kind=("input","output")[column]
        self.monitor_prefs[f"{kind}_device"]=self.ports[column].currentText()
        if self.stream_requested:
            self.stop()
            self.start()

    def toggle(self):
        if self.stream_requested:
            self.stop()
        else:
            self.start()

    def start(self):
        if any(c.currentIndex()<0 for c in self.ports):
            self.feedback.setText("Choose a guitar input and a headphone output.")
            return
        try:
            self.engine.start(*(c.currentData() for c in self.ports))
            self.stream_requested=True
            self.last_error=""
            self.transport.setText("Stop monitoring")
            self.send_button.setEnabled(True)
            self.setWindowTitle("Guitar Desk — Monitoring")
        except Exception as e:
            self.stop()
            self.last_error=str(e)
            self.feedback.setText(self.last_error)

    def stop(self):
        self.stream_requested=False
        self.engine.stop_send()
        self.set_send_state(False)
        self.send_button.setEnabled(False)
        self.engine.stop()
        self.transport.setText("Start monitoring")
        self.setWindowTitle("Guitar Desk")
        self.status.setText("Stopped")
        self.feedback.clear()

    def refresh(self):
        if self.send_button.isChecked() and not self.engine.send_active:
            message=self.engine.send_error or "The Wave Link send stopped."
            self.engine.stop_send()
            self.set_send_state(False,message)
        if self.stream_requested and not self.engine.active:
            msg=self.engine.error or "The audio device stopped. Check the connection and restart monitoring."
            self.stop()
            self.last_error=msg
        now=time.monotonic()
        input_level,output_level,clipped = self.engine.take_levels()
        self.output_db=20*math.log10(max(output_level,1e-6))
        raw=20*math.log10(max(input_level,1e-6))
        self.input_db=raw
        self.meter.db=raw
        if raw>=self.meter.hold or now>=self.held_until:
            self.held_until=now+.7
            self.meter.hold=raw
        self.meter.update()
        self.peak_text.setText(f"{raw:.0f} dBFS" if raw>-88 else "Quiet")
        if self.engine.active:
            self.status.setText(f"Live    ·    {self.engine.latency_ms:.0f} ms driver estimate")
            self.status.setToolTip("Driver estimate for capture and playback buffering. Wireless transmission can add latency.")
            if clipped:
                self.peak_until=now+3
            if now<self.peak_until:
                self.feedback.setText("Line In reached full scale. Lower the source volume until hard strums peak around −12 to −6 dBFS.")
            else:
                self.feedback.setText("")
        elif self.last_error:
            self.feedback.setText(self.last_error)

    def closeEvent(self,event):
        self.timer.stop()
        self.engine.stop()
        try:
            write_data(self.last_path,self.current)
            write_data(MONITOR_PREFS,self.monitor_prefs)
        except OSError as e:
            QMessageBox.warning(self,"Could not save the last tone",str(e))
        super().closeEvent(event)


def run():
    app=QApplication.instance() or QApplication([])
    app.setApplicationName("Guitar Desk")
    app.setWindowIcon(QIcon(str(ROOT / "guitar-desk.ico")))
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window=Studio()
    window.show()
    return app.exec()
