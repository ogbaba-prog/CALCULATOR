#!/usr/bin/env python3
# Advanced Modern Calculator (Flat & Minimal UI)

import sys
import math
import ast
from dataclasses import dataclass, field
from typing import Any, List, Optional
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLineEdit, QGridLayout,
    QVBoxLayout, QTabWidget, QPushButton, QListWidget,
    QFileDialog, QMessageBox, QStyleFactory, QLabel, QHBoxLayout
)

# Allowed functions for safe evaluation
ALLOWED_FUNCS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log, "ln": math.log, "log10": math.log10,
    "exp": math.exp, "abs": abs, "round": round, "floor": math.floor,
    "ceil": math.ceil, "pi": math.pi, "e": math.e
}

ALLOWED_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Load, ast.Call,
    ast.Name, ast.Pow, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
    ast.Add, ast.Sub, ast.USub, ast.UAdd
)

class SafeEvaluator:
    def __init__(self):
        self.env = dict(ALLOWED_FUNCS)

    def eval(self, expression: str) -> Any:
        expr = expression.replace("×", "*").replace("÷", "/").replace("^", "**")
        node = ast.parse(expr, mode="eval")
        for child in ast.walk(node):
            if not isinstance(child, ALLOWED_NODES):
                raise ValueError("UNSUPPORTED EXPRESSION")
            if isinstance(child, ast.Call):
                if not isinstance(child.func, ast.Name) or child.func.id not in self.env:
                    raise ValueError(f"FUNCTION NOT ALLOWED: {getattr(child.func, 'id', '?')}")
        compiled = compile(node, "<expr>", "eval")
        return eval(compiled, {"__builtins__": {}}, self.env)

@dataclass
class Memory:
    value: float = 0.0

@dataclass
class CalcState:
    ans: Optional[float] = None
    memory: Memory = field(default_factory=Memory)
    history: List[str] = field(default_factory=list)

class ModernCalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MODERN CALCULATOR")
        self.setMinimumSize(600, 400)
        self.state = CalcState()
        self.evaluator = SafeEvaluator()

        # Layout
        tabs = QTabWidget()
        tabs.addTab(self.create_basic_tab(), "BASIC")
        tabs.addTab(self.create_scientific_tab(), "SCIENTIFIC")

        container = QWidget()
        vlayout = QVBoxLayout(container)
        vlayout.addWidget(tabs)

        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.load_from_history)
        vlayout.addWidget(QLabel("HISTORY"))
        vlayout.addWidget(self.history_list)

        self.setCentralWidget(container)

    def create_basic_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.display = QLineEdit()
        self.display.setPlaceholderText("TYPE EXPRESSION…")
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setFixedHeight(50)
        layout.addWidget(self.display)

        grid = QGridLayout()
        buttons = [
            "7", "8", "9", "÷", "C",
            "4", "5", "6", "×", "⌫",
            "1", "2", "3", "-", "=",
            "0", ".", "+", "Ans"
        ]
        for i, text in enumerate(buttons):
            btn = QPushButton(text)
            btn.clicked.connect(lambda _, t=text: self.on_button(t))
            grid.addWidget(btn, i // 5, i % 5)
        layout.addLayout(grid)
        return widget

    def create_scientific_tab(self):
        widget = QWidget()
        layout = QGridLayout(widget)
        sci_buttons = [
            "sin", "cos", "tan", "log", "ln",
            "asin", "acos", "atan", "sqrt", "^",
            "(", ")", "pi", "e", "%"
        ]
        for i, text in enumerate(sci_buttons):
            btn = QPushButton(text.upper())
            btn.clicked.connect(lambda _, t=text: self.on_button(t))
            layout.addWidget(btn, i // 5, i % 5)
        return widget

    def on_button(self, text: str):
        if text == "=":
            self.evaluate_current()
        elif text == "C":
            self.display.clear()
        elif text == "⌫":
            self.display.setText(self.display.text()[:-1])
        elif text == "Ans":
            if self.state.ans is not None:
                self.display.insert(str(self.state.ans))
        else:
            self.display.insert(text)

    def evaluate_current(self):
        expr = self.display.text().strip()
        if not expr:
            return
        try:
            result = self.evaluator.eval(expr)
            result_str = str(result).upper()
            line = f"{expr} = {result_str}".upper()
            self.state.ans = float(result) if isinstance(result, (int, float)) else None
            self.state.history.append(line)
            self.history_list.addItem(line)
            self.display.setText(result_str)
        except Exception as e:
            QMessageBox.warning(self, "ERROR", f"COULDN'T EVALUATE:\n{str(e).upper()}")

    def load_from_history(self, item):
        expr = item.text().split("=")[0].strip()
        self.display.setText(expr)

def main():
    QApplication.setStyle(QStyleFactory.create("Fusion"))
    app = QApplication(sys.argv)
    win = ModernCalculator()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
