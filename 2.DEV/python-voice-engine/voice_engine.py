import numpy as np
import soundfile as sf
from dataclasses import dataclass
import random

SAMPLE_RATE = 44100

@dataclass
class VoiceProfile:
    base_pitch: float
    pitch_range: tuple
    vibrato_rate: float
    vibrato_depth: float
    syllable_rate: float
    formant_shift: float
    bit_depth: int
    jitter: float


def lowpass(signal, cutoff=8000, sample_rate=44100):
    # Simple 1-pole RC low-pass
    dt = 1 / sample_rate
    RC = 1 / (2 * np.pi * cutoff)
    alpha = dt / (RC + dt)
    filtered = np.zeros_like(signal)
    filtered[0] = signal[0]
    for i in range(1, len(signal)):
        filtered[i] = filtered[i-1] + alpha * (signal[i] - filtered[i-1])
    return filtered


def quantize(signal, bits):
    levels = 2 ** bits
    return np.round(signal * levels) / levels


def generate_syllable(duration, pitch, profile):
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), False)

    # Vibrato
    vibrato = np.sin(2 * np.pi * profile.vibrato_rate * t) * profile.vibrato_depth
    pitch_curve = pitch * (1 + vibrato)
    pitch_curve = pitch_curve * (1 + np.linspace(-profile.jitter, profile.jitter, len(t)))

    # Randomized harmonics
    waveform = np.sin(2 * np.pi * pitch_curve * t)
    
    glottal_noise = np.random.randn(len(t)) * 0.01
    waveform += glottal_noise

    waveform += random.uniform(0.2, 0.5) * np.sin(2 * np.pi * pitch_curve * 2 * t)
    waveform += random.uniform(0.05, 0.2) * np.sin(2 * np.pi * pitch_curve * 3 * t)
  
    # Small amplitude variation
    waveform *= random.uniform(0.7, 1.0)

    # Envelope
    envelope = np.exp(-5 * t) * np.random.uniform(0.8, 1.0)
    waveform *= envelope

    # Apply low-pass
    waveform = lowpass(waveform, cutoff=3000 * profile.formant_shift)

    # Bit depth
    waveform = quantize(waveform, profile.bit_depth)

    return waveform


def generate_voice(duration, profile):
    syllable_duration = 1 / profile.syllable_rate
    syllable_duration *= random.uniform(0.8, 1.2)  # +/- 20% timing variance


    audio = []

    current_time = 0
    while current_time < duration:
        pitch = profile.base_pitch * random.uniform(
            1 - profile.jitter, 1 + profile.jitter
        )
        pitch = np.clip(pitch, *profile.pitch_range)

        syllable = generate_syllable(syllable_duration, pitch, profile)
        audio.append(syllable)
        current_time += syllable_duration

    return np.concatenate(audio)


if __name__ == "__main__":
    KK_SLIDER = VoiceProfile(
        base_pitch=220,
        pitch_range=(170, 300),
        vibrato_rate=5,
        vibrato_depth=0.5,
        syllable_rate=9.0,
        formant_shift=0.4,
        bit_depth=11,
        jitter=0.0005
    )

    audio = generate_voice(.1, KK_SLIDER)
    sf.write("sylbs/kk_style.wav", audio, SAMPLE_RATE)