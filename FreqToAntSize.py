#!/usr/bin/env python

"""
convert frequancy to wave length

"""

import sys

def get_ant_size(frequency):
    speed_of_light = 299792458  # célérité en m/s
    frequency_hz = int(frequency)
    wavelength = speed_of_light / frequency_hz  # calculer la longueur d'onde en mètres
    
    # Calculs d'antennes
    antenna_quarter = (wavelength / 4) * 100  # antenne quart d'onde en cm
    antenna_half = (wavelength / 2) * 100     # antenne demi-onde en cm
    
    print(f"Fréquence: {frequency_hz/1000:.0f} kHz")
    print(f"Longueur d'onde: {wavelength:.3f} m") 
    print(f"Antenne 1/4 d'onde: {antenna_quarter:.1f} cm")
    print(f"Antenne 1/2 d'onde: {antenna_half:.1f} cm")

# Exemple d'utilisation

if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: <script> <frequency (Hz)>")
        print("\nExemple :")
        print("python ./FreqToAntSize.py 44600625")
        sys.exit(0)

    get_ant_size(sys.argv[1])
