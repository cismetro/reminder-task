import os
import wave
import struct
import math

sounds_dir = os.path.join(os.path.dirname(__file__), 'static', 'sounds')
os.makedirs(sounds_dir, exist_ok=True)

def generate_tone(filename, base_freq, duration, beep_count):
    path = os.path.join(sounds_dir, filename)
    sample_rate = 44100
    with wave.open(path, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        
        for i in range(beep_count):
            # beep
            for j in range(int(sample_rate * duration)):
                value = int(32767.0 * 0.5 * math.sin(2.0 * math.pi * base_freq * j / sample_rate))
                data = struct.pack('<h', value)
                wav_file.writeframesraw(data)
            # silence
            if i < beep_count - 1:
                for j in range(int(sample_rate * 0.1)): # 100ms silence
                    data = struct.pack('<h', 0)
                    wav_file.writeframesraw(data)

generate_tone('notificacao1.wav', 600.0, 0.2, 1)    # Single beep
generate_tone('notificacao2.wav', 800.0, 0.15, 2)   # Double beep
generate_tone('notificacao3.wav', 1000.0, 0.1, 3)   # Triple fast beep
print('Sounds generated successfully')
