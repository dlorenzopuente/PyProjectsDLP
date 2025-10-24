import librosa
import soundfile as sf
from pathlib import Path

cwd=Path().cwd()
print(cwd)

# === Archivos de entrada ===
archivo_origen = "Audio/original/HIIWW37.mp3"
archivo_destino = "Audio/original/HIIWW38.mp3"

# === Parámetros de corte ===
START_TIME = 2  # segundos
DURATION = None    # segundos

# === Cargar audios ===
y,sr = librosa.load(archivo_origen, sr=None, mono= False, offset=START_TIME, duration=DURATION) # Cargar en estéreo

# Mostrar información del audio cargado
print(f"Frecuencia de muestreo: {sr} Hz")
print(f"Número de muestras: {len(y[0])}")
print(f"Duración del audio: {len(y[0])/sr:.2f} segundos")
print(f"Primeras 10 muestras: {y[:10]}")

# === Guardar el audio cortado ===
sf.write(archivo_destino, y.T, sr) # Guardar como archivo estéreo
print(f"Audio guardado como '{archivo_destino}'")