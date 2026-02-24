#!/usr/bin/env python

"""
Lecture et analyse simple de fichiers CS8

Version simplifiée sans dépendances graphiques
"""

import numpy as np
import numpy.fft as fft
import sys
import gc

def analyze_cs8_signal(input_file):
    """
    Analyse un fichier CS8 et affiche les statistiques
    """
    print(f"[*] Analyse du fichier: {input_file}")
    
    try:
        # Lecture des données I/Q
        data = np.memmap(input_file, dtype=np.int8, mode='r')
        
        if len(data) % 2 != 0:
            print("ATTENTION: Nombre impair d'échantillons, troncature du dernier")
            data = data[:-1]
        
        # Séparation I et Q
        real = data[0::2].astype(np.float32)
        imag = data[1::2].astype(np.float32)
        
        print(f"Échantillons I/Q: {len(real)}")
        print(f"Durée du fichier: {len(data)} bytes ({len(data)/1024/1024:.1f} MB)")
        
        # Statistiques I
        print(f"\nCanal I (réel):")
        print(f"  Min: {real.min():6.1f}, Max: {real.max():6.1f}")
        print(f"  Moyen: {real.mean():6.2f}, RMS: {np.sqrt(np.mean(real**2)):6.2f}")
        
        # Statistiques Q  
        print(f"\nCanal Q (imaginaire):")
        print(f"  Min: {imag.min():6.1f}, Max: {imag.max():6.1f}")
        print(f"  Moyen: {imag.mean():6.2f}, RMS: {np.sqrt(np.mean(imag**2)):6.2f}")
        
        # Signal complexe
        iq_complex = real + 1j * imag
        amplitude = np.abs(iq_complex)
        
        print(f"\nAmplitude complexe:")
        print(f"  Min: {amplitude.min():6.2f}, Max: {amplitude.max():6.2f}")
        print(f"  Moyen: {amplitude.mean():6.2f}, RMS: {np.sqrt(np.mean(amplitude**2)):6.2f}")
        
        # Analyse spectrale (petite portion pour éviter problème mémoire)
        if len(iq_complex) > 8192:
            sample_data = iq_complex[:8192]
        else:
            sample_data = iq_complex
            
        print(f"\n[*] Analyse FFT sur {len(sample_data)} échantillons...")
        
        try:
            fft_result = fft.fft(sample_data)
            fft_magnitude = np.abs(fft_result)
            fft_magnitude_db = 20 * np.log10(fft_magnitude + 1e-10)
            
            # Trouver le pic principal
            peak_idx = np.argmax(fft_magnitude)
            peak_freq = peak_idx / len(sample_data) if len(sample_data) > 0 else 0
            
            print(f"FFT réussie:")
            print(f"  Amplitude max: {fft_magnitude_db.max():.1f} dB")
            print(f"  Pic principal à: {peak_freq:.3f} (fréquence normalisée)")
            
        except Exception as e:
            print(f"Erreur FFT: {e}")
        
        # Libération mémoire
        del data, real, imag, iq_complex, amplitude
        gc.collect()
        
        print(f"\nAnalyse terminée avec succès")
        return True
        
    except Exception as e:
        print(f"Erreur: {e}")
        return False

def main():
    if len(sys.argv) != 2:
        print("Usage: python ReadCS8.py <fichier.cs8>")
        print("\nExemple:")
        print("python ReadCS8.py signal.cs8")
        sys.exit(1)
        
    input_file = sys.argv[1]
    analyze_cs8_signal(input_file)

if __name__ == "__main__":
    main()
