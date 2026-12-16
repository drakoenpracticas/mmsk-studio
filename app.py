"""MMSK Studio: Windows diagnostics only. No HID reports are sent."""
import argparse
import re
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from inventory_snapshot import compare_snapshots
from vendor_profile import FIELDS, describe_comparison, read_lighting_profile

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

OBSERVED_RGB = (
    ('Cable USB-C', 'Sigue encendido'),
    ('Receptor 2,4 GHz', 'Se apaga incluso con color fijo'),
    ('Bluetooth', 'Se apaga'),
)

def evidence_text():
    return '\n'.join((
        'RGB al mover una unidad probada (no es una lectura actual):',
        *(f'{mode}: {result}.' for mode, result in OBSERVED_RGB),
        '',
        'El inventario detecta candidatos; si no hay lectura, el RGB es desconocido.',
        'Los perfiles son archivos, no el estado activo.',
        'No sabemos si el RGB continuo puede activarse en inalámbrico.',
    ))

def compare_saved_inventory(parent):
    kinds = [('Capturas de inventario', '*.txt'), ('Todos los archivos', '*')]
    before = filedialog.askopenfilename(parent=parent, title='Captura de inventario anterior',
                                         filetypes=kinds)
    if not before:
        return
    after = filedialog.askopenfilename(parent=parent, title='Captura de inventario posterior',
                                        filetypes=kinds)
    if not after:
        return
    try:
        result = compare_snapshots(before, after)
    except OSError:
        messagebox.showerror('No se pudo comparar', 'No se pudieron leer ambas capturas.',
                             parent=parent)
        return
    except ValueError as error:
        # The parser reports format constraints, never raw file content.
        messagebox.showerror('Captura no válida', str(error), parent=parent)
        return
    window = tk.Toplevel(parent)
    window.title('Comparación de capturas guardadas')
    window.transient(parent)
    window.minsize(420, 230)
    body = ttk.Frame(window, padding=12)
    body.pack(fill='both', expand=True)
    view = tk.Text(body, height=10, width=58, wrap='word')
    scrollbar = ttk.Scrollbar(body, orient='vertical', command=view.yview)
    view.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side='right', fill='y')
    view.pack(side='left', fill='both', expand=True)
    view.insert('1.0', result)
    view.configure(state='disabled')
    ttk.Button(window, text='Cerrar', command=window.destroy).pack(pady=(0, 10))
    window.bind('<Escape>', lambda event: window.destroy())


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
    def compare_profiles():
        kinds = [('Perfiles del fabricante', '*.prof'), ('Todos los archivos', '*')]
        before = filedialog.askopenfilename(title='Perfil antes de cambiar el ajuste', filetypes=kinds)
        if not before:
            return
        after = filedialog.askopenfilename(title='Perfil después de cambiar el ajuste', filetypes=kinds)
        if not after:
            return
        try:
            result = describe_comparison(before, after)
        except (OSError, ValueError):
            messagebox.showerror('No se pudo comparar', 'Revisa que ambos archivos sean perfiles legibles.')
            return
        messagebox.showinfo('Comparación RGB (solo lectura)', result)

    ttk.Button(main, text='Comparar dos perfiles RGB…', command=compare_profiles).pack(anchor='w', pady=(12, 0))
    ttk.Button(main, text='Comparar capturas guardadas…',
               command=lambda: compare_saved_inventory(root)).pack(anchor='w', pady=(5, 0))
    ttk.Button(main, text='Ver resultados de una unidad probada…',
               command=lambda: messagebox.showinfo('Evidencia previa · RGB en movimiento',
                                                   evidence_text(), parent=root)).pack(anchor='w', pady=(5, 0))
    ttk.Label(main, text='No envía comandos HID, no cambia ajustes y no guarda datos.',
              wraplength=560).pack(anchor='w', pady=(13, 0))
    root.mainloop()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--probe', action='store_true', help='listar VID:PID sin abrir la ventana')
    actions.add_argument("--vendor-profile", metavar="FILE", help="leer campos RGB de un perfil oficial sin modificarlo")
    actions.add_argument('--compare-profiles', nargs=2, metavar=('ANTES', 'DESPUÉS'),
                         help='comparar dos perfiles exportados sin modificar archivos ni ratón')
    actions.add_argument('--evidence', action='store_true', help='mostrar pruebas previas sin consultar hardware')
    actions.add_argument('--compare-inventory', nargs=2, metavar=('ANTES', 'DESPUÉS'),
                         help='comparar dos capturas de --probe guardadas en archivos')
    args = parser.parse_args()
    if args.compare_inventory:
        try:
            print(compare_snapshots(*args.compare_inventory))
        except (OSError, ValueError) as error:
            parser.error(str(error))
    elif args.compare_profiles:
        try:
            print(describe_comparison(*args.compare_profiles))
        except (OSError, ValueError) as error:
            parser.error(str(error))
    elif args.vendor_profile:
        try:
            fields = read_lighting_profile(args.vendor_profile)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        for name in FIELDS:
            print(f'{name}={fields.get(name, "no disponible")}')
        print('Valores del archivo, no estado activo del ratón.')
    elif args.evidence:
        print(evidence_text())
    elif args.probe:
        print('\n'.join(sorted(mouse_ids())) or 'Sin ratones USB identificables.')
    else:
        ui()

if __name__ == '__main__':
    main()
