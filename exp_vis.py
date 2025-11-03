from sys import exit
from json import dumps
from threading import Thread
from paho.mqtt.client import Client

from PySide6.QtWidgets import (
    QMainWindow, QGroupBox, QFormLayout, 
    QVBoxLayout, QHBoxLayout, QGridLayout, QFrame,
    QLabel, QSplitter, QWidget
)

from PySide6.QtCore import Qt


def on_connect(client, userdata, flags, reason_code):
        print("MQTT CONNECTED...")
        

class Experiment:
    def __init__(self):
        self.params_ = {}
        self.groups = {}
        self.title = "Experiment"

        self.help_doc = None

        self.client = Client()

        try:
            self.client.connect("localhost", 8000)
            
        except ConnectionRefusedError:
            print("Cannot connect to server")
            exit()

        self.client.on_connect = on_connect

        self.client.subscribe("data")

        self.client.loop_start()

        thread = Thread(target=self.dispatch_payload, daemon=True)
        thread.start()


    """
    add_param

    add new param to experiment
    args:
    name: name of param
    can_visualise: bool = Can this parameter be visualised
    is_const: bool = Can this parameter be changed by user during runtime
    group: None (defult) = any associated user param group
    """
    def add_param(
            self,
            name: str,
            can_visualise: bool,
            is_const: bool,
            get_func: callable,
            group: str = None
    ):
        if name in self.params_.keys():
            print(f"Param {name} already exists. Ignoring this param")
        else:
            if group not in self.groups.keys():
                self.groups[group] = [name]
            else:
                self.groups[group].append(name)

            self.params_[name] = {
                "name": name,
                "can_visualise": can_visualise,
                "is_const": is_const,
                "group": group,
                "callable": get_func
            }

    """
    remove_param
    Remove param from records
    """
    def remove_param(self, name: str):
        self.params_.pop(name)

    """
    generate_payload
    Generates payload schema for mqtt.
    GUI client reads this payload
    """
    def generate_payload(self):
        payload = {}
        for name, param in self.params_.items():
            payload[name] = param['callable']()
        return payload
    
    def set_help_doc(self, url: str):
        self.help_doc = url

    """
    dispatch_payload
    Send payload to client gui.
    GUI client will read this payload and display visuals
    """
    def dispatch_payload(self):
        while True:
            payload = dumps(self.generate_payload())
            self.client.publish("data", payload)

    """
    stop_client

    simple. stop the client
    """
    def stop_client(self):
        self.client.loop_stop()

class Composer:
    def __init__(self, exp: Experiment):
        
        self.exp = exp
        self.window = None

        self.setup_app()

    def setup_app(self):
        self.window = QMainWindow()
        self.window.setWindowTitle(getattr(self.exp, "title", "Experiment Composer"))

        central_widget = QWidget()
        self.window.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        graph_frame = QFrame()
        graph_layout = QGridLayout(graph_frame)
        graph_frame.setLayout(graph_layout)

        sidebar_frame = QFrame()
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        splitter.addWidget(graph_frame)
        splitter.addWidget(sidebar_frame)

        splitter.setSizes([600, 200])

        for box in self.config_group_boxes():
            sidebar_layout.addWidget(box)

    def config_group_boxes(self):
        boxes = []
        for group in self.exp.groups:
            box = QGroupBox(title=group)
            layout = QFormLayout()
            box.setLayout(layout)
            boxes.append(box)
        return boxes

        self.set_params()

    def config_group_boxes(self):
        boxes = []
        for group in self.exp.groups:
            box = QGroupBox(title=group)
            box.setObjectName(f"{group}_box")
            layout = QFormLayout(parent=box)
            box.setLayout(layout)
            boxes.append(box)
        return boxes
    
    def get_box_layout(self, group_name: str):
        widget: QGroupBox = self.window.findChild(QGroupBox, name=f"{group_name}_box")
        return widget.layout()
    
    def set_params(self):
        print(self.exp.params_)
        for param in self.exp.params_.keys():
            if self.exp.params_[param]['group'] != None:
                layout: QFormLayout = self.get_box_layout(self.exp.params_[param]['group'])
                layout.addRow(
                    QLabel(self.exp.params_[param]['name']),
                    QLabel("Sample value")
                )
