"""Offline comparison of sanitized --probe snapshots."""
import re
from pathlib import Path

IDENTIFIER = re.compile(r'[0-9A-Fa-f]{4}:[0-9A-Fa-f]{4}')
NO_DEVICES = 'Sin ratones USB identificables.'
MAX_BYTES = 64 * 1024


def read_snapshot(filename):
    with Path(filename).open('rb') as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('Captura demasiado grande; usa solo la salida de --probe.')
    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    try:
        lines = [line.strip() for line in raw.decode(encoding).splitlines() if line.strip()]
    except UnicodeError:
        raise ValueError('Codificación no reconocida; usa UTF-8 o UTF-16 con BOM.') from None
    if lines == [NO_DEVICES]:
        return set()
    if not lines or any(not IDENTIFIER.fullmatch(line) for line in lines):
        raise ValueError('Captura inválida; debe ser la salida de --probe (no un volcado de Windows).')
    return {line.upper() for line in lines}


def compare_snapshots(before, after):
    initial, current = read_snapshot(before), read_snapshot(after)
    return (
        'Añadidos: ' + (', '.join(sorted(current - initial)) or 'ninguno') + '\n'
        'Retirados: ' + (', '.join(sorted(initial - current)) or 'ninguno') + '\n'
        'Sin cambio: ' + (', '.join(sorted(initial & current)) or 'ninguno') + '\n'
        'Son candidatos por VID:PID; esto no identifica el modelo ni indica el estado del RGB.'
    )
