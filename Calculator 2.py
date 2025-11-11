"""
Scientific Calculator - Python Mini Project (BODMAS Implementation)
Features: BODMAS compliance, scientific functions, radian.

"""

import tkinter as tk
from tkinter import messagebox
import math
from datetime import datetime
import re


class ScientificCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Scientific Calculator")
        self.root.geometry("900x600")
        self.root.config(bg="#1e293b")
        self.root.resizable(False, False)

        # Variables
        self.display_var = tk.StringVar(value="0")
        self.expression = ""  # Store full expression for BODMAS
        self.memory = 0
        self.is_degree = False  # Start with Radian mode
        self.history = []
        self.parentheses_count = 0  # Track parentheses balance

        self.create_ui()
        self.root.bind("<Key>", self.key_press)

    # ---------------- UI ----------------
    def create_ui(self):
        """Create all UI elements"""
        tk.Label(self.root, text="Scientific Calculator",
                 font=("Helvetica", 24, "bold"), fg="white", bg="#1e293b").pack(pady=10)

        # Display
        entry = tk.Entry(self.root, textvariable=self.display_var,
                         font=("Courier", 28, "bold"), bg="#0f172a",
                         fg="white", justify="right", bd=10)
        entry.pack(fill="x", padx=20, pady=10)

        # Status bar for parentheses and mode info
        self.status_frame = tk.Frame(self.root, bg="#1e293b")
        self.status_frame.pack(fill="x", padx=20)
        
        self.status_label = tk.Label(self.status_frame, text="Ready ✓", 
                                     font=("Arial", 10), bg="#1e293b", fg="#00ff00")
        self.status_label.pack(side="left")

        # Mode Button
        mode_frame = tk.Frame(self.root, bg="#1e293b")
        mode_frame.pack(pady=5)

        self.rad_btn = tk.Button(mode_frame, text="RAD", width=10, command=self.toggle_mode,
                                 bg="#9333ea", fg="white", font=("Arial", 10, "bold"))
        self.rad_btn.pack(side="left", padx=5)

        # Buttons Container
        self.create_buttons()

        # History (always visible)
        tk.Label(self.root, text="📜 History", font=("Arial", 12, "bold"),
                 fg="white", bg="#1e293b").pack(pady=(10, 0))
        
        self.history_box = tk.Listbox(self.root, bg="#0f172a", fg="white",
                                      font=("Courier", 10), height=5)
        self.history_box.pack(fill="x", padx=20, pady=5)
        self.history_box.bind("<<ListboxSelect>>", self.load_history)

    def create_buttons(self):
        """Create calculator buttons with split layout"""
        # Main container frame
        main_frame = tk.Frame(self.root, bg="#1e293b")
        main_frame.pack(padx=15, pady=5, fill="both", expand=True)

        # LEFT SIDE - Basic Calculator (Numbers, Operators, Equals, Backspace)
        left_frame = tk.Frame(main_frame, bg="#1e293b")
        left_frame.pack(side="left", padx=5, fill="both", expand=True)

        tk.Label(left_frame, text="Basic", font=("Arial", 12, "bold"),
                 fg="white", bg="#1e293b").pack(pady=5)

        basic_buttons = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "-"],
            ["0", ".", "(", "+"],
            ["⌫", "C", "AC", ")"],
            ["MC", "MR", "M+", "="]
        ]

        basic_grid = tk.Frame(left_frame, bg="#1e293b")
        basic_grid.pack(fill="both", expand=True)

        for r, row in enumerate(basic_buttons):
            for c, text in enumerate(row):
                # Color coding
                if text == "=":
                    bg_color = "#ef4444"  # Red for equals
                elif text in ["C", "AC"]:
                    bg_color = "#dc2626"  # Dark red for clear
                elif text in ["⌫"]:
                    bg_color = "#f97316"  # Orange for backspace
                elif text in ["+", "-", "×", "/", "(", ")"]:
                    bg_color = "#475569"  # Slate for operators
                elif text in ["MC", "MR", "M+"]:
                    bg_color = "#6366f1"  # Indigo for memory
                else:
                    bg_color = "#334155"  # Default dark blue
                
                btn = tk.Button(basic_grid, text=text, font=("Arial", 14, "bold"),
                                bg=bg_color, fg="white", width=6, height=2,
                                command=lambda t=text: self.on_click(t))
                btn.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
                basic_grid.grid_columnconfigure(c, weight=1)
            basic_grid.grid_rowconfigure(r, weight=1)

        # RIGHT SIDE - Scientific Functions
        right_frame = tk.Frame(main_frame, bg="#1e293b")
        right_frame.pack(side="right", padx=5, fill="both", expand=True)

        tk.Label(right_frame, text="Scientific", font=("Arial", 12, "bold"),
                 fg="white", bg="#1e293b").pack(pady=5)

        scientific_buttons = [
            ["sin", "cos", "tan", "^"],
            ["log", "ln", "√", "xʸ"],
            ["x²", "x³", "|x|", "1/x"],
            ["π", "e", "n!", "%"],
            ["M-", "MS", "", ""]
        ]

        sci_grid = tk.Frame(right_frame, bg="#1e293b")
        sci_grid.pack(fill="both", expand=True)

        for r, row in enumerate(scientific_buttons):
            for c, text in enumerate(row):
                if text == "":
                    # Empty space
                    lbl = tk.Label(sci_grid, bg="#1e293b")
                    lbl.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
                else:
                    # Color coding for scientific functions
                    if text in ["M-", "MS"]:
                        bg_color = "#6366f1"  # Indigo for memory
                    elif text in ["^", "xʸ"]:
                        bg_color = "#475569"  # Slate for operators
                    else:
                        bg_color = "#4a5568"  # Gray for functions
                    
                    btn = tk.Button(sci_grid, text=text, font=("Arial", 13, "bold"),
                                    bg=bg_color, fg="white", width=6, height=2,
                                    command=lambda t=text: self.on_click(t))
                    btn.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
                sci_grid.grid_columnconfigure(c, weight=1)
            sci_grid.grid_rowconfigure(r, weight=1)

    # ---------------- Status Updates ----------------
    def update_status(self):
        """Update status label with parentheses count and expression validity"""
        if self.parentheses_count > 0:
            self.status_label.config(
                text=f"⚠ {self.parentheses_count} unclosed parenthesis(es)",
                fg='#ff9933'
            )
        elif self.parentheses_count < 0:
            self.status_label.config(
                text="⚠ Too many closing parentheses",
                fg='#ff3333'
            )
        else:
            self.status_label.config(text="Ready ✓", fg='#00ff00')

    # ---------------- Logic ----------------
    def on_click(self, value):
        """Button click handling with BODMAS support"""
        try:
            if value.isdigit():
                self.input_number(value)
            elif value == ".":
                self.input_decimal()
            elif value == "×":
                self.add_operator("*")
            elif value in ["+", "-", "*", "/", "^"]:
                self.add_operator(value)
            elif value in ["(", ")"]:
                self.add_parenthesis(value)
            elif value == "xʸ":
                self.add_operator("^")
            elif value == "=":
                self.calculate()
            elif value == "C":
                self.backspace()
            elif value == "AC":
                self.clear_all()
            elif value == "⌫":
                self.backspace()
            elif value in ["π", "e"]:
                self.constant(value)
            elif value in ["sin", "cos", "tan", "log", "ln", "√", "x²", "x³", "|x|", "1/x", "n!", "%"]:
                self.scientific(value)
            elif value in ["MC", "MR", "M+", "M-", "MS"]:
                self.memory_ops(value)
        except Exception as e:
            self.display_var.set("Error")
            self.status_label.config(text="Invalid operation", fg="#ff3333")

    def input_number(self, num):
        """Add number to expression"""
        if self.display_var.get() == "0" or self.display_var.get() == "Error":
            self.expression = num
        else:
            self.expression += num
        # Display with × instead of *
        display_expr = self.expression.replace("*", "×")
        self.display_var.set(display_expr)

    def input_decimal(self):
        """Add decimal point"""
        # Check if current number already has a decimal
        parts = re.split(r'[\+\-\*\/\(\)\^]', self.expression)
        if parts and '.' not in parts[-1]:
            if self.expression == "" or self.expression[-1] in "+-*/^(":
                self.expression += "0."
            else:
                self.expression += "."
            # Display with × instead of *
            display_expr = self.expression.replace("*", "×")
            self.display_var.set(display_expr)

    def add_operator(self, op):
        """Add operator to expression"""
        if self.expression and self.expression[-1] not in "+-*/^(":
            if op == "^":
                self.expression += "**"
            else:
                self.expression += op
            # Display with × instead of *
            display_expr = self.expression.replace("*", "×")
            self.display_var.set(display_expr)

    def add_parenthesis(self, paren):
        """Add parenthesis and track balance"""
        if paren == "(":
            self.expression += "("
            self.parentheses_count += 1
        else:
            if self.parentheses_count > 0 and self.expression and self.expression[-1] not in "+-*/^(":
                self.expression += ")"
                self.parentheses_count -= 1
        # Display with × instead of *
        display_expr = self.expression.replace("*", "×")
        self.display_var.set(display_expr)
        self.update_status()

    def calculate(self):
        """
        Calculate expression following BODMAS rules
        Python's eval() naturally follows BODMAS
        """
        if not self.expression:
            return
            
        try:
            # Auto-close unclosed parentheses
            if self.parentheses_count > 0:
                self.expression += ")" * self.parentheses_count
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.status_label.config(
                    text=f"Auto-closed {self.parentheses_count} parenthesis(es)",
                    fg='#ffaa00'
                )
            elif self.parentheses_count < 0:
                raise ValueError("Too many closing parentheses")
            
            # Store original expression for history
            original_expr = self.expression
            
            # Evaluate using Python's eval (follows BODMAS naturally)
            result = eval(self.expression)
            result = round(result, 10)
            
            # Update display
            self.display_var.set(str(result))
            self.add_history(original_expr, result)
            
            # Reset for next calculation
            self.expression = str(result)
            self.parentheses_count = 0
            self.update_status()
            
        except ZeroDivisionError:
            self.display_var.set("Error: Division by zero")
            self.status_label.config(text="Cannot divide by zero", fg='#ff3333')
            self.expression = ""
            self.parentheses_count = 0
            
        except ValueError as e:
            self.display_var.set(f"Error: {str(e)}")
            self.status_label.config(text="Check your expression", fg='#ff3333')
            self.expression = ""
            self.parentheses_count = 0
            
        except Exception as e:
            self.display_var.set("Error: Invalid expression")
            self.status_label.config(text="Syntax error", fg='#ff3333')
            self.expression = ""
            self.parentheses_count = 0

    def clear_all(self):
        """Clear everything"""
        self.expression = ""
        self.display_var.set("0")
        self.parentheses_count = 0
        self.update_status()

    def backspace(self):
        """Remove last character"""
        if self.expression:
            last_char = self.expression[-1]
            if last_char == "(":
                self.parentheses_count -= 1
            elif last_char == ")":
                self.parentheses_count += 1
            
            # Handle ** (exponentiation) as single unit
            if len(self.expression) >= 2 and self.expression[-2:] == "**":
                self.expression = self.expression[:-2]
            else:
                self.expression = self.expression[:-1]
            
            # Display with × instead of *
            display_expr = self.expression.replace("*", "×") if self.expression else "0"
            self.display_var.set(display_expr)
            self.update_status()

    # ---------------- Functions ----------------
    def scientific(self, func):
        """Apply scientific function to current number or insert function"""
        try:
            if func in ["sin", "cos", "tan"]:
                # Insert function that will work with expression
                func_name = f"math.{func}(math.radians(" if self.is_degree else f"math.{func}("
                self.expression += func_name
                self.parentheses_count += 2 if self.is_degree else 1
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.update_status()
                
            elif func == "log":
                self.expression += "math.log10("
                self.parentheses_count += 1
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.update_status()
                
            elif func == "ln":
                self.expression += "math.log("
                self.parentheses_count += 1
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.update_status()
                
            elif func == "√":
                self.expression += "math.sqrt("
                self.parentheses_count += 1
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.update_status()
                
            elif func == "x²":
                if self.expression and self.expression[-1] not in "+-*/^(":
                    self.expression += "**2"
                    # Display with × instead of *
                    display_expr = self.expression.replace("*", "×")
                    self.display_var.set(display_expr)
                    
            elif func == "x³":
                if self.expression and self.expression[-1] not in "+-*/^(":
                    self.expression += "**3"
                    # Display with × instead of *
                    display_expr = self.expression.replace("*", "×")
                    self.display_var.set(display_expr)
                    
            elif func == "|x|":
                self.expression += "abs("
                self.parentheses_count += 1
                # Display with × instead of *
                display_expr = self.expression.replace("*", "×")
                self.display_var.set(display_expr)
                self.update_status()
                
            elif func == "1/x":
                if self.expression and self.expression[-1] not in "+-*/^(":
                    self.expression = f"(1/({self.expression}))"
                    # Display with × instead of *
                    display_expr = self.expression.replace("*", "×")
                    self.display_var.set(display_expr)
                    
            elif func == "n!":
                if self.expression and self.expression[-1] not in "+-*/^(":
                    # Calculate factorial immediately
                    val = float(self.expression)
                    if val < 0 or val != int(val):
                        raise ValueError("Factorial only for non-negative integers")
                    result = math.factorial(int(val))
                    self.add_history(f"{int(val)}!", result)
                    self.expression = str(result)
                    self.display_var.set(self.expression)
                    
            elif func == "%":
                if self.expression and self.expression[-1] not in "+-*/^(":
                    self.expression += "/100"
                    # Display with × instead of *
                    display_expr = self.expression.replace("*", "×")
                    self.display_var.set(display_expr)
                    
        except Exception as e:
            self.display_var.set("Error")
            self.status_label.config(text=str(e), fg="#ff3333")

    def constant(self, c):
        """Add mathematical constant"""
        val = str(math.pi) if c == "π" else str(math.e)
        if self.display_var.get() == "0" or self.display_var.get() == "Error":
            self.expression = val
        else:
            self.expression += val
        # Display with × instead of *
        display_expr = self.expression.replace("*", "×")
        self.display_var.set(display_expr)

    # ---------------- Memory ----------------
    def memory_ops(self, key):
        """Memory operations"""
        try:
            if key == "MC":
                self.memory = 0
            elif key == "MR":
                self.expression = str(self.memory)
                self.display_var.set(self.expression)
            elif key == "M+":
                val = float(self.expression) if self.expression else 0
                self.memory += val
            elif key == "M-":
                val = float(self.expression) if self.expression else 0
                self.memory -= val
            elif key == "MS":
                val = float(self.expression) if self.expression else 0
                self.memory = val
            
            # Update status message instead of label
            if key == "MC":
                self.status_label.config(text="Memory cleared", fg='#00ff00')
            elif key in ["M+", "M-", "MS"]:
                self.status_label.config(text=f"Memory: {round(self.memory, 4)}", fg='#00ff00')
        except:
            pass

    # ---------------- History ----------------
    def add_history(self, expr, result):
        """Add calculation to history"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        # Clean up expression for display
        display_expr = expr.replace("math.sin(math.radians(", "sin(")
        display_expr = display_expr.replace("math.cos(math.radians(", "cos(")
        display_expr = display_expr.replace("math.tan(math.radians(", "tan(")
        display_expr = display_expr.replace("math.sin(", "sin(")
        display_expr = display_expr.replace("math.cos(", "cos(")
        display_expr = display_expr.replace("math.tan(", "tan(")
        display_expr = display_expr.replace("math.log10(", "log(")
        display_expr = display_expr.replace("math.log(", "ln(")
        display_expr = display_expr.replace("math.sqrt(", "√(")
        display_expr = display_expr.replace("abs(", "|")
        display_expr = display_expr.replace("**", "^")
        display_expr = display_expr.replace("*", "×")  # Show × in history
        
        entry = f"[{timestamp}] {display_expr} = {result}"
        self.history.insert(0, entry)
        if len(self.history) > 50:
            self.history.pop()
        self.history_box.delete(0, tk.END)
        for item in self.history:
            self.history_box.insert(tk.END, item)

    def load_history(self, event):
        """Load result from history"""
        selection = self.history_box.curselection()
        if selection:
            result = self.history[selection[0]].split("= ")[-1]
            self.expression = result
            self.display_var.set(result)

    # ---------------- Mode ----------------
    def toggle_mode(self):
        """Toggle between degree and radian mode"""
        self.is_degree = not self.is_degree
        if self.is_degree:
            self.rad_btn.config(text="DEG", bg="#9333ea")
        else:
            self.rad_btn.config(text="RAD", bg="#9333ea")

    # ---------------- Keyboard ----------------
    def key_press(self, event):
        """Handle keyboard input"""
        key = event.char
        if key.isdigit():
            self.input_number(key)
        elif key == ".":
            self.input_decimal()
        elif key in "+-*/":
            self.add_operator(key)
        elif key in "()":
            self.add_parenthesis(key)
        elif key == "^":
            self.add_operator("^")
        elif key == "\r":
            self.calculate()
        elif key.lower() == "c":
            self.clear_all()
        elif event.keysym == "BackSpace":
            self.backspace()


# ---------------- Main ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ScientificCalculator(root)
    root.mainloop()