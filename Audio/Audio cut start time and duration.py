import librosa
import soundfile as sf
from pathlib import Path
import selectionpopups

# === Archivos de entrada ===
print("Seleccione el archivo de audio de origen:")
source_file = selectionpopups.open_file_dialog()
print("Seleccione la carpeta de destino para guardar el audio cortado:")
samples_path = Path(selectionpopups.open_folder_dialog())
sample_name = source_file.split("/")[-1]
sample_file = samples_path / sample_name
print(f"Nombre del archivo seleccionado: {sample_file}")

# === Parámetros de corte ===
START_TIME = 90  # segundos
DURATION = 4   # segundos

# === Cargar audios ===
y,sr = librosa.load(source_file, sr=None, mono= False, offset=START_TIME, duration=DURATION) # Cargar en estéreo

# Mostrar información del audio cargado
print(f"Frecuencia de muestreo: {sr} Hz")
print(f"Número de muestras: {len(y[0])}")
print(f"Duración del audio: {len(y[0])/sr:.2f} segundos")
print(f"Primeras 10 muestras: {y[:10]}")

# === Guardar el audio cortado ===
sf.write(sample_file, y.T, sr) # Guardar como archivo estéreo
print(f"Audio guardado como '{sample_file}'")