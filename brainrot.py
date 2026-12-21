# Библиотечный API: render() → Video (mp4 в памяти или файл), Video.ffmpeg() — склейка с другим видео.
#   from brainrot import render
#   clip = render('plinko', seed=42)                 # mp4 в памяти, файла нет
#   clip = render('plinko', out='x.mp4')             # файл на диске
#   loop = render('plinko', crop='half')             # 1080×960
#   loop.ffmpeg('-i', 'streamer.mp4', '-filter_complex', '[1:v]scale=1080:960[top];[top][0:v]vstack',
#               out='final.mp4')                     # стример сверху, луп снизу
import os
import subprocess
import tempfile

from engine.params import resolve
from engine.render import render_video, find_ffmpeg
from engine.stage import AREAS
from presets import PRESETS, by_id

def _run_ffmpeg(ff, args, stdin):
    """ffmpeg с подаваемым stdin; при падении — RuntimeError с stderr (не sys.exit: убил бы процесс хоста)."""
    r = subprocess.run([ff, '-y', '-loglevel', 'error', *args], input=stdin, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f'ffmpeg упал с кодом {r.returncode}:\n{r.stderr.decode(errors="replace")}')

class Video:
    """Готовый mp4: в памяти (data) или на диске (path). У склеенного клипа fps/size/seconds неизвестны."""
    def __init__(self, data=None, fps=None, size=None, seconds=None, path=None):
        self.data, self.fps, self.size, self.seconds, self.path = data, fps, size, seconds, path

    def ffmpeg(self, *args, out=None):
        """ffmpeg с клипом как входом 0: `-i <клип> *args`. Без out — mp4 в памяти, с out — файл.
        Клип в памяти подаётся через stdin (не зациклить — отрендерите seconds ≥ длины второго видео)."""
        ff = find_ffmpeg()
        if self.path:  # файл на диске — по пути (seekable), иначе bytes через pipe
            src, stdin = ['-i', self.path], None
        else:
            src, stdin = ['-i', 'pipe:0'], self.data
        if out:
            _run_ffmpeg(ff, [*src, *args, out], stdin)
            return Video(path=out)
        with tempfile.TemporaryDirectory() as d:  # в память — через файл: обычный mp4 не пишется в pipe
            dst = os.path.join(d, 'clip.mp4')
            _run_ffmpeg(ff, [*src, *args, dst], stdin)
            with open(dst, 'rb') as f:
                return Video(data=f.read())

def render(preset, *, seed=1, seconds=10, fps=30, res=None, ss=2, crop='full', glow=0.55, bg='black',
           title='', counters=False, sim=1, sound=True, out=None, quiet=False, **params):
    """Пресет → Video. preset — id или dict пресета; параметры пресета — kwargs с ключами как у CLI-флагов
    (имена сервисных аргументов = имена флагов CLI, поэтому speed/area достаются пресету).
    out задан → файл (Video.path, data=None), иначе mp4 в памяти (Video.data). res по умолчанию — размер
    области crop. Опечатка в параметре или выход за диапазон — ValueError, падение ffmpeg — RuntimeError."""
    preset = by_id(preset) if isinstance(preset, str) else preset
    res = res or (AREAS[crop]['w'], AREAS[crop]['h'])
    kw = dict(seconds=seconds, fps=fps, res=res, ss=ss, area=crop, glow=glow, bg=bg, title=title,
              counters=counters, speed=sim, sound=sound, quiet=quiet)
    if out:
        render_video(preset, resolve(preset, params), seed, out=out, **kw)
        return Video(fps=fps, size=res, seconds=seconds, path=out)
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, 'clip.mp4')
        render_video(preset, resolve(preset, params), seed, out=tmp, **kw)
        with open(tmp, 'rb') as f:
            return Video(data=f.read(), fps=fps, size=res, seconds=seconds)
