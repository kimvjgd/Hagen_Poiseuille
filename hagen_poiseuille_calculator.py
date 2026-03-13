import tkinter as tk
from tkinter import ttk, messagebox
import math


# Store the latest calculated Q in SI unit (m^3/s)
latest_q_m3s = None


def parse_input(expr):
    """
    Convert a string expression into a float.
    Supported examples:
    - 4*10^5
    - 10^-3
    - 1/2
    - sqrt(2)
    - pi
    - 2*pi*10^-3
    """
    try:
        expr = expr.strip().replace("^", "**")

        allowed_names = {
            "pi": math.pi,
            "e": math.e,
            "sqrt": math.sqrt
        }

        value = eval(expr, {"__builtins__": None}, allowed_names)
        return float(value)

    except Exception:
        raise ValueError(f"Invalid expression: {expr}")


def q_to_m3s(value, unit):
    """Convert flow rate to m^3/s."""
    if unit == "m^3/s":
        return value
    elif unit == "mL/min":
        return value * 1e-6 / 60.0
    else:
        raise ValueError(f"Unsupported flow rate unit: {unit}")


def q_from_m3s(value, unit):
    """Convert flow rate from m^3/s to selected unit."""
    if unit == "m^3/s":
        return value
    elif unit == "mL/min":
        return value * 1e6 * 60.0
    else:
        raise ValueError(f"Unsupported flow rate unit: {unit}")


def format_result(value):
    return f"{value:.6e}"


def update_q_display():
    """Update displayed Q result when unit selection changes."""
    global latest_q_m3s

    if latest_q_m3s is None:
        result_q_var.set("Result will appear here.")
        return

    selected_unit = q_output_unit_var.get()
    Q_display = q_from_m3s(latest_q_m3s, selected_unit)
    result_q_var.set(format_result(Q_display))


def calculate_q():
    global latest_q_m3s

    try:
        r = parse_input(entry_r.get())
        delta_p = parse_input(entry_dp.get())
        viscosity = parse_input(entry_viscosity.get())
        L = parse_input(entry_L.get())

        if r <= 0 or viscosity <= 0 or L <= 0:
            raise ValueError("r, viscosity, and L must be positive.")

        # Hagen-Poiseuille result in m^3/s
        latest_q_m3s = (math.pi * (r ** 4) * delta_p) / (8 * viscosity * L)

        update_q_display()

    except ValueError as e:
        messagebox.showerror("Input Error", f"Please enter valid values.\n{e}")


def calculate_pressure():
    try:
        Q_input = parse_input(entry_Q.get())
        r = parse_input(entry_r2.get())
        viscosity = parse_input(entry_viscosity2.get())
        L = parse_input(entry_L2.get())

        if r <= 0 or viscosity <= 0 or L <= 0:
            raise ValueError("r, viscosity, and L must be positive.")

        selected_unit = q_input_unit_var.get()
        Q_m3s = q_to_m3s(Q_input, selected_unit)

        delta_p = (8 * viscosity * L * Q_m3s) / (math.pi * (r ** 4))
        result_p_var.set(f"{format_result(delta_p)} Pa")

    except ValueError as e:
        messagebox.showerror("Input Error", f"Please enter valid values.\n{e}")


# Main window
root = tk.Tk()
root.title("Hagen-Poiseuille Calculator")
root.geometry("700x560")
root.resizable(False, False)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

# ---------------------------
# Tab 1: Calculate Q
# ---------------------------
frame_q = ttk.Frame(notebook, padding=15)
notebook.add(frame_q, text="Calculate Q")

ttk.Label(frame_q, text="Radius r (m):").grid(row=0, column=0, sticky="w", pady=5)
entry_r = ttk.Entry(frame_q, width=32)
entry_r.grid(row=0, column=1, pady=5, padx=5)

ttk.Label(frame_q, text="Pressure difference ΔP (Pa):").grid(row=1, column=0, sticky="w", pady=5)
entry_dp = ttk.Entry(frame_q, width=32)
entry_dp.grid(row=1, column=1, pady=5, padx=5)

ttk.Label(frame_q, text="Viscosity μ (Pa·s):").grid(row=2, column=0, sticky="w", pady=5)
entry_viscosity = ttk.Entry(frame_q, width=32)
entry_viscosity.grid(row=2, column=1, pady=5, padx=5)

ttk.Label(frame_q, text="Length L (m):").grid(row=3, column=0, sticky="w", pady=5)
entry_L = ttk.Entry(frame_q, width=32)
entry_L.grid(row=3, column=1, pady=5, padx=5)

ttk.Button(frame_q, text="Calculate Q", command=calculate_q).grid(
    row=4, column=0, columnspan=3, pady=15
)

result_q_var = tk.StringVar(value="Result will appear here.")
ttk.Label(frame_q, text="Flow rate Q:").grid(row=5, column=0, sticky="w", pady=5)
ttk.Label(frame_q, textvariable=result_q_var, foreground="blue").grid(
    row=5, column=1, sticky="w", pady=5
)

q_output_unit_var = tk.StringVar(value="m^3/s")
q_output_unit_menu = ttk.Combobox(
    frame_q,
    textvariable=q_output_unit_var,
    values=["m^3/s", "mL/min"],
    state="readonly",
    width=10
)
q_output_unit_menu.grid(row=5, column=2, sticky="w", padx=5, pady=5)
q_output_unit_menu.bind("<<ComboboxSelected>>", lambda event: update_q_display())

# ---------------------------
# Tab 2: Calculate Pressure
# ---------------------------
frame_p = ttk.Frame(notebook, padding=15)
notebook.add(frame_p, text="Calculate Pressure")

ttk.Label(frame_p, text="Flow rate Q:").grid(row=0, column=0, sticky="w", pady=5)
entry_Q = ttk.Entry(frame_p, width=32)
entry_Q.grid(row=0, column=1, pady=5, padx=5)

q_input_unit_var = tk.StringVar(value="m^3/s")
q_input_unit_menu = ttk.Combobox(
    frame_p,
    textvariable=q_input_unit_var,
    values=["m^3/s", "mL/min"],
    state="readonly",
    width=10
)
q_input_unit_menu.grid(row=0, column=2, sticky="w", padx=5, pady=5)

ttk.Label(frame_p, text="Radius r (m):").grid(row=1, column=0, sticky="w", pady=5)
entry_r2 = ttk.Entry(frame_p, width=32)
entry_r2.grid(row=1, column=1, pady=5, padx=5)

ttk.Label(frame_p, text="Viscosity μ (Pa·s):").grid(row=2, column=0, sticky="w", pady=5)
entry_viscosity2 = ttk.Entry(frame_p, width=32)
entry_viscosity2.grid(row=2, column=1, pady=5, padx=5)

ttk.Label(frame_p, text="Length L (m):").grid(row=3, column=0, sticky="w", pady=5)
entry_L2 = ttk.Entry(frame_p, width=32)
entry_L2.grid(row=3, column=1, pady=5, padx=5)

ttk.Button(frame_p, text="Calculate Pressure", command=calculate_pressure).grid(
    row=4, column=0, columnspan=3, pady=15
)

result_p_var = tk.StringVar(value="Result will appear here.")
ttk.Label(frame_p, text="Pressure difference ΔP:").grid(row=5, column=0, sticky="w", pady=5)
ttk.Label(frame_p, textvariable=result_p_var, foreground="blue").grid(
    row=5, column=1, sticky="w", pady=5
)

# Bottom info
info_text = (
    "Equations:\n"
    "Q = (π r^4 ΔP) / (8 μ L)\n"
    "ΔP = (8 μ L Q) / (π r^4)\n\n"
    "Supported input examples:\n"
    "4*10^5, 10^-3, 1/2, sqrt(2), pi, 2*pi*10^-3\n\n"
    "Supported flow rate units:\n"
    "m^3/s, mL/min\n\n"
    "Recommended base units:\n"
    "r: m, ΔP: Pa, μ: Pa·s, L: m"
)

ttk.Label(root, text=info_text, justify="left").pack(padx=10, pady=5)

root.mainloop()