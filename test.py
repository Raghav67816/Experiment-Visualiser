from time import sleep
from exp_vis import Experiment, Composer
from PySide6.QtWidgets import QApplication

class ExpText(Experiment):
    def __init__(self):
        super(ExpText, self).__init__()

        self.title = "Test"

        self.val = 0
        self.add_param(
            "val",
            True,
            False,
            self.get_val,
            "random"
        )

    def get_val(self):
        return self.val

    def step(self):
        self.val += 1

exp = ExpText()
app = QApplication()
composer = Composer(exp)
composer.window.show()
app.exec()
