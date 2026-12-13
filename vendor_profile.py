"""Read the three RGB fields from a Mars Gaming profile, without modifying it."""
from pathlib import Path

FIELDS = ('LedMode', 'LedMoveOFF', 'LedSleepTime')
MAX_BYTES = 2 * 1024 * 1024

def read_lighting_profile(path):
    with Path(path).open('rb') as profile:
        raw = profile.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('El perfil supera 2 MiB.')
    codec = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    text = raw.decode(codec, errors='replace')
    in_profile = False
    result = {}
    seen = set()
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            in_profile = line[1:-1].casefold() == 'profile'
        elif in_profile:
            key, sep, value = line.partition('=')
            key, value = key.strip(), value.strip()
            if sep and key in FIELDS:
                if key in seen:
                    raise ValueError(f'Campo duplicado: {key}')
                seen.add(key)
                if value.isascii() and value.isdecimal() and len(value) <= 6:
                    result[key] = int(value)
    return result


def describe_comparison(before_path, after_path):
    """Report only lighting fields; never echo paths, macros, or other data."""
    before = read_lighting_profile(before_path)
    after = read_lighting_profile(after_path)
    if not before and not after:
        return "Ninguno de los perfiles contiene campos RGB reconocidos."
    lines = []
    for field in FIELDS:
        if field in before or field in after:
            left = before.get(field, "no disponible")
            right = after.get(field, "no disponible")
            status = "sin cambio" if left == right else "cambio"
            lines.append(f"{field}: {left} -> {right} ({status})")
    lines.append("Valores de los archivos; no confirman el estado del ratón.")
    return "\n".join(lines)
