# Общие помощники для пресетов.
import math


def banner(g, x, y, text, color):
    g.text(x, y, text, 72, color, weight=900, anchor='mm', family='Unbounded',
           stroke_w=10, stroke_color='rgba(0,0,0,0.8)')


def js_round(x):
    """Math.round из JS: половина всегда вверх (Python round() на .5 ловит к чётности)."""
    return math.floor(x + 0.5)


def v8_sort(items, rng):
    """Array.prototype.sort с компаратором rng() − 0.5 — как в V8 (для «Гонки шариков»: порядок цветов на старте).
    Результат зависит от того, в каком порядке алгоритм вызывает компаратор, поэтому воспроизведён дословно
    путь V8 для коротких массивов (third_party/v8/builtins/array-sort.tq): BinaryInsertionSort — каждый элемент
    с первого ставится бинарным поиском на место. Эталон — трассы Edge 159 (Chrome/159), см. test_smoke.py."""
    # shortcut: сверен с Edge для n ≤ 15 (диапазон «Участников» 2–12); с n = 16 V8 сортирует иначе — дописать, если параметр расширят
    a = list(items)
    for i in range(1, len(a)):
        pivot, left, right = a[i], 0, i
        while left < right:
            mid = left + ((right - left) >> 1)
            if rng() < 0.5:  # Compare(pivot, a[mid]) < 0
                right = mid
            else:
                left = mid + 1
        for p in range(i, left, -1):
            a[p] = a[p - 1]
        a[left] = pivot
    return a


def round_arc(g, cx, cy, r, a0, a1, color, width, caps=True):
    """Дуга (canvas arc + stroke): caps=True — круглые концы (lineCap='round'), иначе плоские ('butt')."""
    g.arc(cx, cy, r, a0, a1, color, width, caps)
