import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import messagebox

# ---------------- Fuzzy system setup ----------------
LSD = ctrl.Antecedent(np.arange(0, 10.5, 0.5), 'LSD')
DMT = ctrl.Antecedent(np.arange(0, 10.5, 0.5), 'DMT')
PCP = ctrl.Antecedent(np.arange(0, 10.5, 0.5), 'PCP')
alucinogeno = ctrl.Consequent(np.arange(0, 10.5, 0.5), 'alucinogeno')

LSD['baja']    = fuzz.trapmf(LSD.universe, [0, 0, 1.5, 3])
LSD['mediana'] = fuzz.trapmf(LSD.universe, [2.5, 4, 7, 7.5])
LSD['alta']    = fuzz.trapmf(LSD.universe, [7, 9, 10, 10])

DMT['baja']    = fuzz.trapmf(DMT.universe, [0, 0, 4, 5])
DMT['mediana'] = fuzz.trapmf(DMT.universe, [4, 6, 7, 8])
DMT['alta']    = fuzz.trapmf(DMT.universe, [7, 9, 10, 10])

PCP['baja']    = fuzz.trapmf(PCP.universe, [0, 0, 4, 5])
PCP['mediana'] = fuzz.trapmf(PCP.universe, [4, 6, 7, 8])
PCP['alta']    = fuzz.trapmf(PCP.universe, [7, 9, 10, 10])

alucinogeno['tolerable'] = fuzz.trimf(alucinogeno.universe, [0, 0, 3])
alucinogeno['peligrosa'] = fuzz.trimf(alucinogeno.universe, [2, 5, 8])
alucinogeno['letal']     = fuzz.trimf(alucinogeno.universe, [7, 10, 10])

rule1  = ctrl.Rule(LSD['baja'] & DMT['baja'] & PCP['baja'], alucinogeno['tolerable'])
rule2  = ctrl.Rule(LSD['mediana'] & DMT['baja'] & PCP['baja'], alucinogeno['peligrosa'])
rule3  = ctrl.Rule(LSD['baja'] & DMT['mediana'] & PCP['baja'], alucinogeno['tolerable'])
rule4  = ctrl.Rule(LSD['baja'] & DMT['baja'] & PCP['mediana'], alucinogeno['tolerable'])
rule5  = ctrl.Rule(LSD['mediana'] & DMT['mediana'] & PCP['baja'], alucinogeno['peligrosa'])
rule6  = ctrl.Rule(LSD['mediana'] & DMT['baja'] & PCP['mediana'], alucinogeno['peligrosa'])
rule7  = ctrl.Rule(LSD['baja'] & DMT['mediana'] & PCP['mediana'], alucinogeno['tolerable'])
rule8  = ctrl.Rule(LSD['alta'], alucinogeno['peligrosa'])
rule9  = ctrl.Rule(DMT['alta'], alucinogeno['peligrosa'])
rule10 = ctrl.Rule(PCP['alta'], alucinogeno['peligrosa'])

alucinogeno_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5,
                                       rule6, rule7, rule8, rule9, rule10])

# ---------------- Interfaz gráfica ----------------
root = tk.Tk()
root.title("Sistema Difuso de Alucinógenos")
root.geometry("360x240")
root.resizable(False, False)

tk.Label(root, text="LSD (0-10):").grid(row=0, column=0, padx=8, pady=8, sticky="e")
entry_lsd = tk.Entry(root, width=10)
entry_lsd.grid(row=0, column=1, padx=8, pady=8)
entry_lsd.insert(0, "0")

tk.Label(root, text="DMT (0-10):").grid(row=1, column=0, padx=8, pady=8, sticky="e")
entry_dmt = tk.Entry(root, width=10)
entry_dmt.grid(row=1, column=1, padx=8, pady=8)
entry_dmt.insert(0, "0")

tk.Label(root, text="PCP (0-10):").grid(row=2, column=0, padx=8, pady=8, sticky="e")
entry_pcp = tk.Entry(root, width=10)
entry_pcp.grid(row=2, column=1, padx=8, pady=8)
entry_pcp.insert(0, "0")

resultado_label = tk.Label(root, text="Valor de la salida: -")
resultado_label.grid(row=3, column=0, columnspan=2, pady=10)

# Las funciones se definen DESPUÉS de crear los widgets para que existan las variables
def calcular():
    try:
        valorLSD = float(entry_lsd.get())
        valorDMT = float(entry_dmt.get())
        valorPCP = float(entry_pcp.get())

        if not (0 <= valorLSD <= 10 and 0 <= valorDMT <= 10 and 0 <= valorPCP <= 10):
            messagebox.showerror("Error", "Todos los valores deben estar entre 0 y 10.")
            return

        # Crear nueva simulación por cada cálculo (evitamos estados sucios)
        prop = ctrl.ControlSystemSimulation(alucinogeno_ctrl)
        prop.input['LSD'] = valorLSD
        prop.input['DMT'] = valorDMT
        prop.input['PCP'] = valorPCP
        prop.compute()

        resultado = prop.output['alucinogeno']
        resultado_label.config(text=f"Valor de la salida: {resultado:.2f}")

        # Guardar la última simulación para graficar
        root.last_prop = prop

    except ValueError:
        messagebox.showerror("Error", "Ingrese valores numéricos válidos.")
    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error: {e}")

def mostrar_grafica():
    try:
        if not hasattr(root, "last_prop"):
            messagebox.showerror("Error", "Primero calcule un resultado antes de mostrar la gráfica.")
            return

        # Cerrar figuras previas (limpieza)
        plt.close("all")
        alucinogeno.view(sim=root.last_prop)
        plt.show()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo mostrar la gráfica: {e}")

calcular_btn = tk.Button(root, text="Calcular", width=12, command=calcular)
calcular_btn.grid(row=4, column=0, pady=8)

grafica_btn = tk.Button(root, text="Mostrar gráfica", width=14, command=mostrar_grafica)
grafica_btn.grid(row=4, column=1, pady=8)

root.mainloop()
