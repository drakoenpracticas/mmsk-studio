# MM-SK Studio

Utilidad comunitaria para Windows, no afiliada a Mars Gaming. Este MVP compara el inventario de ratones antes y después de cambiar de conexión y permite anotar si el RGB se apaga al moverlo durante la sesión. No controla el RGB todavía.

## Abrir y verificar

Con Python 3 y Tk instalados:
- `py app.py` abre la ventana.
- `py app.py --probe` muestra candidatos por VID:PID, sin números de serie.
- `py app.py --evidence` muestra pruebas previas, sin consultar hardware.
- `py -m unittest -v` ejecuta las pruebas.

La app usa el inventario de solo lectura de Windows, no envía comandos al ratón ni transmite datos. El identificador de un receptor puede ser compartido por varios modelos; Bluetooth puede no exponer un VID:PID USB en esta consulta. No detectar el ratón o el receptor no indica que el RGB esté apagado.

## Comparar perfiles RGB sin conectar el ratón

Abre **Comparar dos perfiles RGB…** o ejecuta `py app.py --compare-profiles antes.prof despues.prof` con dos perfiles exportados desde el software oficial. Solo se muestran tres campos de iluminación, sin copiar macros ni guardar cambios. Puedes inspeccionar un único perfil con `py app.py --vendor-profile antes.prof`.

La comparación muestra lo que contienen los archivos; no indica qué acepta el firmware ni modifica el estado del ratón.

## Qué sabemos del RGB en movimiento

**Ver resultados de una unidad probada…** muestra estas observaciones del [seguimiento #1](https://github.com/drakoenpracticas/mmsk-studio/issues/1), no el estado actual:

| Conexión | RGB mientras se mueve |
| --- | --- |
| USB-C | Se mantiene encendido |
| 2,4 GHz | Se apaga, incluso con color fijo |
| Bluetooth | Se apaga |

La vista no detecta luces ni identifica un límite de firmware. Que en esa unidad se apague en inalámbrico no demuestra que sea imposible cambiar ese comportamiento.

## Hoja de ruta

1. Verificar la identidad por modo antes de probar cualquier control.
2. Verificar qué ajustes soporta el software oficial y documentar los límites; no asumir que el RGB permanente es programable.
3. Diseñar perfiles y controles de RGB, DPI, brillo, batería y botones solo para funciones comprobadas por modelo y conexión. Mantener la detección separada del control y no escribir si el dispositivo no está identificado. Sin flashear firmware.
