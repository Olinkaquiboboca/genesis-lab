"""Replace a local effect using a short, authorized PCM16 WAV recording.
No downloads, dependencies or runtime changes. Original kept on first import.
"""
import argparse
import json
import os
import struct
import tempfile
import wave
from pathlib import Path

NAMES = ('pick', 'drop', 'scan', 'dose', 'read', 'discover', 'reply', 'clump', 'retry')
RATE = 22050
ROOT = Path(__file__).resolve().parents[1] / 'lab/assets/sfx'


def convert(path):
    with wave.open(str(path), 'rb') as w:
        channels, width, rate, count = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        if channels not in (1, 2) or width != 2 or not 8000 <= rate <= 48000:
            raise ValueError('Use WAV PCM de 16 bits, mono ou estéreo, 8–48 kHz.')
        if not .06 <= count / rate <= .95:
            raise ValueError('Recorte o efeito para 0,06–0,95 segundo antes de importar.')
        raw = w.readframes(count)
        if len(raw) != count * channels * 2:
            raise ValueError('WAV incompleto.')
    values = struct.unpack('<' + 'h' * (count * channels), raw)
    samples = [sum(values[i:i+channels]) / channels for i in range(0, len(values), channels)]
    dc = sum(samples) / count
    samples = [x - dc for x in samples]
    # Area averaging for downsampling; linear interpolation for upsampling.
    size = round(count * RATE / rate)
    step = rate / RATE
    out = []
    for i in range(size):
        a = min(count - 1, i * step)
        if step <= 1:
            j = int(a); f = a - j
            v = samples[j] * (1 - f) + samples[min(count - 1, j + 1)] * f
        else:
            b = min(count, a + step); j = int(a); v = 0
            while j < b:
                v += samples[j] * (min(b, j + 1) - max(a, j)); j += 1
            v /= b - a
        out.append(v)
    peak = max(map(abs, out))
    if peak < 70:
        raise ValueError('A gravação está praticamente silenciosa.')
    gain = min(2.0, 16000 / peak)
    fade = round(.004 * RATE)
    data = [round(x * gain * min(1, i / fade, (size - 1 - i) / fade)) for i, x in enumerate(out)]
    return struct.pack('<' + 'h' * size, *data)


def replace(name, recording, credit, root=ROOT):
    if name not in NAMES or not credit.strip():
        raise ValueError('Informe um efeito permitido e a autoria/licença.')
    data = convert(recording)
    root = Path(root); dest = root / (name + '.wav')
    if not dest.is_file():
        raise ValueError('Efeito original ausente: execute dentro de um projeto completo.')
    manifest = root / 'recordings.json'
    info = json.loads(manifest.read_text()) if manifest.exists() else {}
    backup = root.parent / 'sfx-original' / dest.name
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        backup.write_bytes(dest.read_bytes())
    # Prepare complete replacement and attribution before changing the WAV.
    fd, temp = tempfile.mkstemp(suffix='.wav', dir=root); os.close(fd)
    try:
        with wave.open(temp, 'wb') as w:
            w.setparams((1, 2, RATE, 0, 'NONE', 'not compressed')); w.writeframes(data)
        info[name] = {'credit_and_license': credit, 'processing': 'mono PCM16, 22050 Hz, DC removal, bounded gain, fades', 'input_name': Path(recording).name}
        manifest.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n')
        os.replace(temp, dest)
    finally:
        Path(temp).unlink(missing_ok=True)
    return dest


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('effect', choices=NAMES)
    p.add_argument('wav', type=Path)
    p.add_argument('--credit', required=True, help='Autoria, origem e licença/permissão da gravação.')
    a = p.parse_args()
    try:
        print('Substituído:', replace(a.effect, a.wav, a.credit))
    except (ValueError, OSError, wave.Error, EOFError) as exc:
        p.exit(1, f'Não importado: {exc}\n')
