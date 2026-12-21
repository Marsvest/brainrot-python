# Работа с параметрами: значения по умолчанию + проверка. Порция src/params.js (CLI-части).
def defaults(preset):
    return {p['key']: p['def'] for p in preset['params']}

def resolve(preset, overrides):
    """Умолчания пресета + поданные значения. Неизвестный ключ, недопустимый select или выход за
    диапазон range — ValueError: молчаливый clamp/ignore маскировал бы опечатку."""
    meta = {p['key']: p for p in preset['params']}
    unknown = overrides.keys() - meta.keys()
    if unknown:
        raise ValueError(f'пресет "{preset["id"]}": неизвестные параметры: {", ".join(sorted(unknown))}')
    params = defaults(preset)
    for key, v in overrides.items():
        p = meta[key]
        if p['type'] == 'range' and not p['min'] <= v <= p['max']:
            raise ValueError(f'пресет "{preset["id"]}": {key}={v!r} вне диапазона {p["min"]}–{p["max"]}')
        if p['type'] == 'select' and v not in [o for o, _ in p['options']]:
            raise ValueError(f'пресет "{preset["id"]}": {key}={v!r}, допустимо: {", ".join(o for o, _ in p["options"])}')
        params[key] = v
    return params
