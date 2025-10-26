from typing import Any
import librosa
import soundfile as sf
import numpy as np
from scipy.signal import fftconvolve, find_peaks
import matplotlib.pyplot as plt
from enum import Enum
from pathlib import Path
import selectionpopups
import audiologger

class PEAK_SELECTION_METHOD(Enum):
    FIRST = 1
    HIGHEST = 2

# === Parámetros ===
# === Frecuencia reducida para búsqueda ===
SR_COMP = 8000  # puedes probar 4000 si aún quieres más velocidad


def read_audio_filenames (folder_path: str, extensions: tuple = ('.mp3', '.wav')) -> list[str]:
    """Lee los nombres de archivos de audio en una carpeta dada con extensiones específicas."""
    folder = Path(folder_path)
    return [str(file) for file in folder.iterdir() if file.suffix.lower() in extensions]
 

def adapt_signal(y: np.ndarray, orig_sr: int | float, target_sr: int | float) -> np.ndarray:
     # Se convierten las señales a mono para simplificar la correlación 
    y_mono = np.mean(y, axis=0) if y.ndim == 2 else y
    # Se resamplean las señales a una frecuencia más baja para acelerar el proceso
    return librosa.resample(y_mono, orig_sr=orig_sr, target_sr=target_sr)

def correlate_signals(sig1:np.ndarray, sig2:np.ndarray) -> np.ndarray:
 
    """Calcula la correlación cruzada entre dos señales"""
    print("Buscando coincidencia en baja resolución...")
    # Se calcula la correlación cruzada usando FFT para mayor velocidad
    return fftconvolve(sig1, sig2[::-1], mode='valid')

def plot_correlation(correlation: np.ndarray, sr_sig1: int | float, sr_comp: int | float) -> None:
    """Grafica la correlación cruzada."""
    
    tiempos = np.arange(len(correlation)) * (sr_sig1 / sr_comp) / sr_sig1
    plt.figure(figsize=(10, 4))
    plt.plot(tiempos, correlation)
    plt.title("Correlación Cruzada")
    plt.xlabel("Tiempo (s)")
    plt.ylabel("Amplitud de Correlación")
    plt.grid()
    plt.show()

def find_matches(correlation: np.ndarray, threshold: float = 0.8) -> np.ndarray:
    """Encuentra el índice de la mejor coincidencia en la correlación y lo escala a la frecuencia original."""  
    peaks, properties = find_peaks(correlation, height=threshold * np.max(correlation))
    print(f"Picos encontrados en la correlación: {peaks}, alturas: {properties['peak_heights']}")
    return peaks

def rescale_matches (matches: np.ndarray, from_sr: int | float, to_sr: int | float) -> np.ndarray:
    """Convierte los índices de coincidencia de la frecuencia origen a la frecuencia destino"""
    return (matches * (to_sr / from_sr)).astype(np.intp)

def define_slices(matches: np.ndarray, profile: list[bool], last_index: int) -> list[tuple[int, int]]:
    """Define las porciones a cortar basándose en los índices de coincidencia y un perfil booleano."""
    slices = []
    start_index = 0
    for match, start in zip(matches, profile):
        if start:
            start_index = int(match)
            final = True
        else:
            slices.append((start_index, int(match))) 
            final = False
    if final:
        slices.append((start_index, last_index))  
    return slices


def save_to_dict(file_name: str, matches: np.ndarray) -> dict:
    """Guarda los índices de coincidencia en un diccionario."""
    return {file_name: matches.tolist()}

def save_to_json(data: dict, json_file: str) -> None:
    """Guarda el diccionario en un archivo JSON."""
    import json
    with open(json_file, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Datos guardados en {json_file}")


def find_best_match(correlation: np.ndarray, peaks_threshold: float = 0.9, method: PEAK_SELECTION_METHOD = PEAK_SELECTION_METHOD.FIRST) -> np.intp:
    """Encuentra el índice de la mejor coincidencia en la correlación y lo escala a la frecuencia original."""  
    match_index: np.intp = np.argmax(correlation)
    print(f"Índice de mejor coincidencia (baja resolución): {match_index}")
    if method == PEAK_SELECTION_METHOD.FIRST:
        peaks, properties = find_peaks(correlation, height=peaks_threshold * correlation[match_index])
        print(f"Picos encontrados en la correlación: {peaks}, alturas: {properties['peak_heights']}")
        if len(peaks) > 0:
            match_index = peaks[0]
            print(f"Usando el primer pico en el índice: {match_index}")
    return match_index

def rescale_match(match: int, original_sr: int | float, low_sr: int | float) -> int:
    """Convierte el índice de coincidencia de la frecuencia baja a la frecuencia original."""
    
    return int(match * (original_sr / low_sr))    

def match_index_at_sample_end(match_index: int, sample_length: int) -> int:
    """Ajusta el índice de coincidencia para que apunte al final de la muestra."""
    
    return match_index + sample_length

def cut_slice(y: np.ndarray, lower_index: int, higher_index: int) -> np.ndarray:
    """Corta una porción del audio entre dos índices."""
    
    if y.ndim == 2:
        return y[:, lower_index:higher_index]  # mantener ambos canales
    else:
        return y[lower_index:higher_index]

def remove_slice(y: np.ndarray, lower_index: int, higher_index: int) -> np.ndarray:
    """Elimina una porción del audio entre dos índices."""
    
    if y.ndim == 2:
        return np.concatenate((y[:, :lower_index], y[:, higher_index:]), axis=1)  # mantener ambos canales
    else:
        return np.concatenate((y[:lower_index], y[higher_index:]))
    
def remove_slices(y: np.ndarray, slices: list[tuple[int, int]]) -> np.ndarray:
    """Elimina múltiples porciones del audio dadas por una lista de tuplas (lower_index, higher_index)."""
    
    y_processed = y
    offset = 0  # para ajustar los índices después de cada eliminación
    for lower_index, higher_index in slices:
        adjusted_lower = lower_index - offset
        adjusted_higher = higher_index - offset
        y_processed = remove_slice(y_processed, adjusted_lower, adjusted_higher)
        offset += (higher_index - lower_index)
    return y_processed
    
def cut_audio_at_match(y_full: np.ndarray, match_index: int) -> np.ndarray:
    """Corta el audio original en el punto de coincidencia."""
    
    if y_full.ndim == 2:
        return y_full[:, match_index:]  # mantener ambos canales
    else:
        return y_full[match_index:]
    
def save_audio(file_path: str, y: np.ndarray, sr: int | float) -> None: 
    """Guarda el audio en un archivo."""
    
    sf.write(file_path, y.T, sr)  # .T si está en forma (canales, muestras)
    print(f"Audio guardado como {file_path}")
    
def main()-> None:
    # === Archivos de entrada ===
    logger = audiologger.setup_logging("Audio App")
    print("Selecciona la carpeta con los audios originales:")
    audios_path = selectionpopups.open_folder_dialog()
    print("Selecciona el archivo con la muestra a encontrar:")
    sample_file = selectionpopups.open_file_dialog()
    print("Selecciona la carpeta donde se guardarán los audios procesados:")
    processed_path = selectionpopups.open_folder_dialog()
    
    matches_dict: dict[str, Any] = {}
    
    y_sample, sr_sample = librosa.load(sample_file, sr=None, mono=False)
    logger.debug(f"Muestra cargada: {sample_file} (sr={sr_sample}, shape={y_sample.shape})")
    y_sample_comp = adapt_signal(y_sample, sr_sample, SR_COMP)
    
# === Cargar audios en ESTÉREO y a su sr nativo - mono=False conserva los canales ===
    filenames = read_audio_filenames(audios_path)
    logger.debug(f"Archivos de audio encontrados: {filenames}")
    for audio_file in filenames:
        y_audio, sr_audio = librosa.load(audio_file, sr=None, mono=False)
        logger.debug(f"Audio cargado: {audio_file} (sr={sr_audio}, shape={y_audio.shape})")
        y_audio_comp = adapt_signal(y_audio, sr_audio, SR_COMP)

        # Calcular correlación
        correlacion = correlate_signals(y_audio_comp, y_sample_comp)

        # Graficar correlación
        # plot_correlation(correlacion, sr_audio, SR_COMP)

    # Encontrar mejor coincidencia
        matches = find_matches(correlacion)
        matches_rescaled = rescale_matches(matches, SR_COMP, sr_audio)
        logger.debug(f"Índices de coincidencia en frecuencia original: {matches_rescaled}")
        logger.debug(f"Tiempo(s) de coincidencia: {[int(m / sr_audio) for m in matches_rescaled]} segundos")
        matches_dict[audio_file] = matches_rescaled.tolist()
        slices = define_slices(matches_rescaled, [False, True] * (len(matches_rescaled) // 2 + 1), len(y_audio[0]))   
        logger.debug(f"Porciones a eliminar: {slices}")
    save_to_json(matches_dict, "PyProjectsDLP/Audio/records/matches.json")
    
    
""" 
    match_full = rescale_match(match, sr_audio_full, SR_COMP)
    if REMOVE_SAMPLE:
        sample_size = y_sample_full.shape[1] if y_sample_full.ndim == 2 else len(y_sample_full)
        match_full = match_index_at_sample_end(match_full, sample_size)

    # Cortar audio en el punto de coincidencia

    y_processed = cut_audio_at_match(y_audio_full, match_full) 

    # Guardar audio cortado
    save_audio(processed_file, y_processed, sr_audio_full) """

if __name__ == "__main__":
    main()
    
