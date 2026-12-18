# MM-SK Studio

Utilidad comunitaria para Windows, no afiliada a Mars Gaming. Este MVP compara el inventario de ratones antes y después de cambiar de conexión y permite anotar si el RGB se apaga al moverlo durante la sesión. No controla el RGB todavía.

## Abrir y verificar

En Windows, descarga el ZIP desde **Code → Download ZIP**, extráelo completo y haz doble clic en `Abrir-MM-SK-Studio.cmd`. Necesitas Python 3, su lanzador `py` y Tcl/Tk. No instala nada ni requiere permisos de administrador. Para comprobar los requisitos sin abrir la ventana, ejecuta `Abrir-MM-SK-Studio.cmd --check`.

También puedes usar estos comandos:
- `py app.py` abre la ventana.
- `py app.py --probe` muestra candidatos por VID:PID, sin números de serie.
- `py app.py --evidence` muestra pruebas previas, sin consultar hardware.
- `py -m unittest -v` ejecuta las pruebas.

La app usa el inventario de solo lectura de Windows, no envía comandos al ratón ni transmite datos. El identificador de un receptor puede ser compartido por varios modelos; Bluetooth puede no exponer un VID:PID USB en esta consulta. No detectar el ratón o el receptor no indica que el RGB esté apagado.

## Comparar el inventario sin el ratón conectado

Si ya tienes dos capturas de `--probe`, puedes compararlas sin consultar Windows ni el ratón. Para generar nuevas capturas en Windows, puedes usar `py app.py --probe > antes.txt` y guardar el segundo estado como `despues.txt`. En la ventana, selecciona **Comparar capturas guardadas…** y elige los dos archivos en ese orden. También puedes usar `py app.py --compare-inventory antes.txt despues.txt`.

Se aceptan UTF-8 y UTF-16 con BOM (redirección de Windows PowerShell). Solo se admiten identificadores VID:PID o el mensaje de inventario vacío de la app; no uses volcados completos de Windows. La diferencia identifica candidatos, no el modelo, la cantidad de dispositivos que comparten un identificador ni el estado de iluminación.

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

## Emparejamiento Bluetooth y opciones del software oficial

Si el MM-SK no aparece al añadir un dispositivo en Windows:

1. Pon el selector del ratón en **BT**.
2. Mantén pulsados a la vez el botón izquierdo, la rueda (como botón) y el botón derecho durante **3 segundos**, hasta que el indicador parpadee.
3. En Windows, abre **Configuración → Bluetooth y dispositivos → Agregar dispositivo → Bluetooth**. El manual no indica con qué nombre se anuncia el ratón.

| Conexión | ¿Se pueden configurar los ajustes desde el software oficial de Windows? |
| --- | --- |
| USB-C (cable) | Sí |
| Receptor 2,4 GHz (2.4GPRO) | Sí |
| Bluetooth | No |

El manual indica que los ajustes se guardan en el ratón. Eso no garantiza que todos los efectos se comporten igual en Bluetooth: el parpadeo indica emparejamiento, no que el RGB decorativo pueda quedarse encendido durante el movimiento.

Fuentes: [ficha oficial de Mars Gaming](https://marsgaming.eu/es/ratones/raton-gaming-inalambrico-vertical-mm-sk) y [manual del MM-SK (fig. 2 y sección de software)](https://gzhls.at/blob/ldb/1/6/d/7/257c41ba28f0a16f147c2e103d76b238ef22.pdf).

## Hoja de ruta

1. Verificar la identidad por modo antes de probar cualquier control.
2. Verificar qué ajustes soporta el software oficial y documentar los límites; no asumir que el RGB permanente es programable.
3. Diseñar perfiles y controles de RGB, DPI, brillo, batería y botones solo para funciones comprobadas por modelo y conexión. Mantener la detección separada del control y no escribir si el dispositivo no está identificado. Sin flashear firmware.
