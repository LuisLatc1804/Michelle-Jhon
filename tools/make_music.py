#!/usr/bin/env python3
"""Genera una melodía original y suave (tipo caja de música) en assets/musica.mp3.
Duración: 16 compases a 76 BPM (~50.5 s) en bucle sin cortes.
Uso: python3 tools/make_music.py
"""
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'musica.mp3')
TMP = os.path.join(ROOT, '.tmp')
SR = 44100
BPM = 76.0
BEAT = 60.0 / BPM
BARS = 16
LOOP = BARS * 4 * BEAT


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


# ---- progresión: (bajo, acorde para pad/arpegio) -------------------------
CHORDS = {
    'F':  (41, [53, 57, 60]),
    'C/E': (40, [52, 55, 60]),
    'Dm': (38, [50, 53, 57]),
    'Bb': (34, [46, 50, 53]),
    'Am': (45, [45, 48, 52]),
    'C':  (36, [48, 52, 55]),
}
PROGRESION = ['F', 'C/E', 'Dm', 'Bb', 'F', 'Am', 'Bb', 'C',
              'Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'C', 'F']

# ---- melodía: por compás, notas (midi, beat_inicio, duración) -----------
MELODIA = [
    [(84, 0, 1), (81, 1, 1), (77, 2, 1), (81, 3, 1)],
    [(79, 0, 1), (76, 1, 1), (72, 2, 1), (76, 3, 1)],
    [(81, 0, 1), (77, 1, 1), (74, 2, 1), (77, 3, 1)],
    [(82, 0, 1), (77, 1, 1), (74, 2, 1), (77, 3, 1)],
    [(84, 0, 1), (81, 1, 1), (77, 2, 1), (81, 3, 1)],
    [(84, 0, 1), (81, 1, 1), (76, 2, 1), (81, 3, 1)],
    [(86, 0, 1), (82, 1, 1), (77, 2, 1), (82, 3, 1)],
    [(84, 0, 1), (79, 1, 1), (76, 2, 1), (79, 3, 1)],
    [(77, 0, 1), (81, 1, 1), (86, 2, 1), (81, 3, 1)],
    [(77, 0, 1), (82, 1, 1), (86, 2, 1), (82, 3, 1)],
    [(81, 0, 1), (84, 1, 1), (89, 2, 1), (84, 3, 1)],
    [(79, 0, 1), (84, 1, 1), (88, 2, 1), (84, 3, 1)],
    [(74, 0, 1), (77, 1, 1), (81, 2, 1), (86, 3, 1)],
    [(82, 0, 1), (86, 1, 1), (89, 2, 1), (86, 3, 1)],
    [(84, 0, 1), (79, 1, 1), (76, 2, 1), (79, 3, 1)],
    [(77, 0, 2), (81, 2, 1), (84, 3, 1)],
]


def add(buf, start, sig):
    """sig puede ser mono (N,) o estéreo (2, N); se mezcla en buf a partir de start (s)."""
    i0 = int(round(start * SR))
    if sig.ndim == 1:
        sig = np.vstack([sig, sig])
    if i0 < 0:
        sig = sig[:, -i0:]
        i0 = 0
    if i0 >= buf.shape[1]:
        return
    n = min(sig.shape[1], buf.shape[1] - i0)
    buf[:, i0:i0 + n] += sig[:, :n]


def caja_musica(freq, dur, amp, decaimiento=0.95):
    """Timbre de caja de música: parciales inarmónicos con decaimiento rápido."""
    t = np.arange(int(dur * SR)) / SR
    ataque = np.minimum(1.0, t / 0.006)
    sig = np.zeros_like(t)
    parciales = [(1.0, 1.00, 1.00), (2.0, 0.34, 0.55), (3.01, 0.13, 0.32),
                 (4.18, 0.06, 0.20), (5.43, 0.03, 0.13), (6.8, 0.015, 0.09)]
    for mult, a, d in parciales:
        sig += a * np.sin(2 * np.pi * freq * mult * t + 0.0) * np.exp(-t / (decaimiento * d))
    # pequeño "click" de la lengüeta
    click = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.004) * 0.06
    return amp * ataque * (sig + click)


def pad(freq, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1.0, t / 0.6) * np.minimum(1.0, (dur - t) / 0.8)
    env = np.clip(env, 0, 1)
    det = 1.0 + 0.0015 * np.sin(2 * np.pi * 0.23 * t)
    sig = (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t) * 0.5
           + 0.6 * np.sin(2 * np.pi * freq * det * t + 0.8))
    return amp * env * sig / 1.9


def bajo(freq, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1.0, t / 0.03) * np.exp(-t / 1.4)
    return amp * env * (np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2 * t))


def reverb_ir(dur=2.4, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for ch in range(2):
        noise = rng.normal(0, 1, n)
        # suavizar para que sea cálida
        for _ in range(3):
            noise = np.convolve(noise, np.ones(24) / 24, mode='same')
        ir[ch] = noise * np.exp(-t / 0.55) * np.minimum(1.0, t / 0.02)
    ir = np.vstack([ir[0], ir[1]])
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    return ir


def convolucion_fft(sig, ir):
    n = len(sig) + len(ir) - 1
    nfft = 1 << (n - 1).bit_length()
    out = np.fft.irfft(np.fft.rfft(sig, nfft) * np.fft.rfft(ir, nfft), nfft)[:n]
    return out


def main():
    total = int((LOOP + 4.0) * SR)
    seco = np.zeros((2, total))
    envio = np.zeros((2, total))  # lo que va al reverb

    def pan(mono, p):
        """p en [-1, 1] -> balance estéreo de potencia constante"""
        a = (p + 1) * np.pi / 4
        return np.vstack([mono * np.cos(a), mono * np.sin(a)])

    for b, nombre in enumerate(PROGRESION):
        t_bar = b * 4 * BEAT
        bass_n, pad_notes = CHORDS[nombre]

        # bajo: negra 1 y negra 3 (octava 2)
        for beat in (0, 2):
            s = bajo(midi(bass_n), 2.4, 0.20)
            add(seco, t_bar + beat * BEAT, pan(s, 0))
            add(envio, t_bar + beat * BEAT, pan(s, 0) * 0.12)

        # pad: acorde sostenido todo el compás
        for n in pad_notes:
            s = pad(midi(n), 4 * BEAT + 0.6, 0.055)
            add(seco, t_bar - 0.15, pan(s, 0))
            add(envio, t_bar - 0.15, pan(s, 0) * 0.5)

        # arpegio en corcheas (caja de música)
        t0, t1, t2 = pad_notes[0] + 12, pad_notes[1] + 12, pad_notes[2] + 12
        arp = [t0, t1, t2, t1 + 12, t2, t1 + 12, t2, t1]
        for k, n in enumerate(arp):
            acento = 1.0 if k in (0, 4) else 0.72
            s = caja_musica(midi(n), 1.8, 0.115 * acento)
            tt = t_bar + k * BEAT / 2
            add(seco, tt, pan(s, -0.25))
            add(envio, tt, pan(s, -0.25) * 0.55)

        # melodía
        for n, beat, dur in MELODIA[b]:
            s = caja_musica(midi(n), 2.6, 0.23, decaimiento=1.25)
            tt = t_bar + beat * BEAT
            add(seco, tt, pan(s, 0.18))
            add(envio, tt, pan(s, 0.18) * 0.65)

    # reverb (estéreo: cada canal con su propia IR)
    ir = reverb_ir()
    húmedo = np.zeros_like(seco)
    for ch in range(2):
        conv = convolucion_fft(envio[ch], ir[ch])[:seco.shape[1]]
        húmedo[ch, :len(conv)] = conv
    mezcla = seco + 0.55 * húmedo

    # plegar la cola del reverb sobre el inicio -> bucle sin cortes
    loop_n = int(round(LOOP * SR))
    salida = mezcla[:, :loop_n].copy()
    cola = mezcla[:, loop_n:]
    salida[:, :cola.shape[1]] += cola

    # fundido cruzado mínimo en el punto de unión por seguridad
    fade = int(0.02 * SR)
    ramp = np.linspace(0, 1, fade)
    salida[:, :fade] *= ramp
    salida[:, -fade:] *= ramp[::-1]

    # normalizar
    pico = np.max(np.abs(salida))
    salida = salida / pico * 0.88
    rms = np.sqrt(np.mean(salida ** 2))
    print(f'loop {LOOP:.2f}s | pico normalizado 0.88 | RMS {20 * np.log10(rms):.1f} dBFS')

    os.makedirs(TMP, exist_ok=True)
    wav_path = os.path.join(TMP, 'musica.wav')
    pcm = (salida.T * 32767).astype('<i2')
    with wave.open(wav_path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav_path,
                    '-codec:a', 'libmp3lame', '-b:a', '128k', '-ar', '44100', OUT], check=True)
    print(f'musica.mp3 -> {os.path.getsize(OUT) / 1024:.0f} KB')


if __name__ == '__main__':
    main()
