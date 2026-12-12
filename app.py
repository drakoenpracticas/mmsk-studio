"""MMSK Studio: Windows diagnostics only. No HID reports are sent."""
import argparse
import re
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox

ID_RE = re.compile(r'\bVID_([0-9a-f]{4})&PID_([0-9a-f]{4})', re.I)

def parse_ids(output):
    return {f'{vid.upper()}:{pid.upper()}' for vid, pid in ID_RE.findall(output)}

def difference(before, after):
    return sorted(after - before), sorted(before - after)

def mouse_ids():
    result = subprocess.run(
        ['pnputil.exe', '/enum-devices', '/connected', '/class', 'Mouse'],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8,
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
    )
    if result.returncode:
        raise RuntimeError(f'Windows no pudo enumerar los ratones (código {result.returncode}).')
    return parse_ids(result.stdout.decode('ascii', errors='replace'))

def ui():
    root = tk.Tk()
    root.title('MM-SK Studio · Diagnóstico')
    root.minsize(630, 430)
    main = ttk.Frame(root, padding=23)
    main.pack(fill='both', expand=True)
    ttk.Label(main, text='MM-SK Studio', font=('Segoe UI', 22, 'bold')).pack(anchor='w')
    ttk.Label(main, text='Diagnóstico RGB · Solo lectura · Windows').pack(anchor='w', pady=(0, 15))
    ttk.Label(main, text='1. Captura el estado inicial.  2. Cambia de conexión.  3. Compara.',
              wraplength=560).pack(anchor='w')
    panel = ttk.Frame(main)
    panel.pack(fill='x', pady=9)
    state = {'base': None}
    output = tk.StringVar(value='Aún no se ha capturado ningún estado.')
    def capture(compare=False):
        try:
            current = mouse_ids()
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            messagebox.showerror('No se pudo leer el inventario', str(error))
            return
        if not compare:
            state['base'] = current
            go.state(['!disabled'])
            output.set('Estado inicial: ' + (', '.join(sorted(current)) or 'sin ratones USB identificables'))
            return
        added, removed = difference(state['base'], current)
        output.set('Nuevos: ' + (', '.join(added) or 'ninguno') + '\nRetirados: ' +
                   (', '.join(removed) or 'ninguno') +
                   '\nUn VID:PID compartido no confirma el modelo; Bluetooth puede no salir aquí.')
    ttk.Button(panel, text='Capturar estado inicial', command=capture).pack(side='left', padx=(0, 8))
    go = ttk.Button(panel, text='Comparar con el estado inicial', command=lambda: capture(True))
    go.state(['disabled'])
    go.pack(side='left')
    ttk.Label(main, textvariable=output, wraplength=565).pack(anchor='w', pady=(0, 16))
    observations = ttk.LabelFrame(main, text='Prueba visual · ¿El RGB se apaga al moverlo?', padding=10)
    observations.pack(fill='x')
    for row, name in enumerate(('Cable USB-C', 'Receptor 2,4 GHz', 'Bluetooth')):
        ttk.Label(observations, text=name).grid(row=row, column=0, sticky='w', padx=(0, 18), pady=3)
        ttk.Combobox(observations, state='readonly',
                     values=('Sin probar', 'Sí, se apaga', 'No, sigue encendido')).grid(row=row, column=1, sticky='ew')
        observations.grid_slaves(row=row, column=1)[0].current(0)
    ttk.Label(main, text='No envía comandos HID, no cambia ajustes y no guarda datos.',
              wraplength=560).pack(anchor='w', pady=(13, 0))
    root.mainloop()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true', help='listar VID:PID sin abrir la ventana')
    args = parser.parse_args()
    if args.probe:
        print('\n'.join(sorted(mouse_ids())) or 'Sin ratones USB identificables.')
    else:
        ui()

if __name__ == '__main__':
    main()
