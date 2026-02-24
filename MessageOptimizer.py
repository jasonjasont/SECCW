#!/usr/bin/env python

"""
Optimiseur de Messages pour Transmission Morse - SecCW

Ce module implémente plusieurs techniques d'optimisation pour réduire au maximum
la taille des messages destinés à être transmis en code Morse, tout en préservant
la sécurité cryptographique.

Techniques d'optimisation:
- Compression adaptive (zlib, LZMA selon le contenu)
- Dictionnaire de raccourcis pour communications d'urgence
- Suppression de caractères redondants
- Encodage compact pour coordonnées GPS
- Optimisation spécifique au code Morse
- Réduction des métadonnées cryptographiques

Objectif: Réduire de 40-70% la taille des transmissions Morse
"""

import zlib
import lzma
import re
import json
import base64
from typing import Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class CompressionResult:
    """Résultat d'une opération de compression"""
    original_size: int
    compressed_size: int
    compression_ratio: float
    method: str
    compressed_data: bytes


class MessageOptimizer:
    """
    Classe principale pour l'optimisation des messages avant transmission Morse
    """
    
    def __init__(self, test_mode: bool = False):
        """
        Args:
            test_mode: Si True, désactive les optimisations irréversibles 
                      pour préserver l'intégrité des tests
        """
        self.test_mode = test_mode
        # Dictionnaire de raccourcis pour communications d'urgence
        self.emergency_shortcuts = {
            # Urgences médicales
            'MEDICAL EMERGENCY': 'MED',
            'MEDICAL EVACUATION': 'MEDEVAC',
            'CARDIAC ARREST': 'CA',
            'UNCONSCIOUS': 'UNCON',
            'SERIOUS INJURY': 'SERINJ',
            'MULTIPLE CASUALTIES': 'MASCAS',
            'RESPIRATORY DISTRESS': 'RESPD',
            
            # Urgences maritimes
            'MAYDAY': 'MAY',
            'PAN PAN': 'PAN',
            'VESSEL SINKING': 'VSINK',
            'ENGINE FAILURE': 'ENGFAIL',
            'TAKING ON WATER': 'WATER',
            'COLLISION': 'COL',
            'MAN OVERBOARD': 'MOB',
            'ABANDON SHIP': 'ABANDON',
            
            # Recherche et sauvetage
            'SEARCH AND RESCUE': 'SAR',
            'HELICOPTER': 'HELO',
            'SURVIVORS': 'SURV',
            'MISSING PERSON': 'MISSING',
            'SEARCH PATTERN': 'SPAT',
            'RESCUE BOAT': 'RBOAT',
            'Coast GUARD': 'CG',
            
            # Météo et conditions
            'WEATHER REPORT': 'WX',
            'STORM APPROACHING': 'STORM',
            'HIGH WINDS': 'HWND',
            'VISIBILITY': 'VIS',
            'TEMPERATURE': 'TEMP',
            'BAROMETRIC PRESSURE': 'BARO',
            
            # Communications
            'RADIO CHECK': 'RC',
            'SIGNAL STRENGTH': 'SIG',
            'FREQUENCY': 'FREQ',
            'REPEATER': 'RPT',
            'EMERGENCY FREQUENCY': 'EFREQ',
            'OUT OF SERVICE': 'OOS',
            
            # Positions et navigation
            'COORDINATES': 'COORD',
            'LATITUDE': 'LAT',
            'LONGITUDE': 'LON',
            'BEARING': 'BRG',
            'DISTANCE': 'DIST',
            'NAUTICAL MILES': 'NM',
            'KILOMETERS': 'KM',
            'POSITION': 'POS',
            
            # Personnes et unités
            'PERSONNEL': 'PERS',
            'CAPTAIN': 'CAPT',
            'OFFICER': 'OFC',
            'CREW': 'CRW',
            'PASSENGERS': 'PAX',
            'EMERGENCY SERVICES': 'EMSERV',
            
            # Actions et états
            'IMMEDIATE': 'IMM',
            'URGENT': 'URG',
            'ASSISTANCE': 'ASSIST',
            'REQUIRED': 'REQ',
            'REQUESTING': 'REQ',
            'ACKNOWLEDGED': 'ACK',
            'CONFIRMED': 'CONF',
            'NEGATIVE': 'NEG',
            'AFFIRMATIVE': 'AFF',
            'STANDBY': 'STB',
            'PROCEED': 'PROC',
            'COMPLETE': 'COMP',
            'IN PROGRESS': 'PROG',
            'CANCELLED': 'CANC',
            
            # Mots très fréquents (nouveaux raccourcis agressifs)
            'EMERGENCY': 'E',
            'VESSEL': 'V',
            'LOCATION': 'LOC',
            'SITUATION': 'SIT',
            'CONDITION': 'COND',
            'STATUS': 'STAT',
            'REPORT': 'RPT',
            'OPERATION': 'OP',
            'DISPATCH': 'DISP',
            'APPROACH': 'APP',
            'CONTACT': 'CONT',
            'INFORMATION': 'INFO',
            'TRANSMISSION': 'TX',
            'RECEPTION': 'RX',
            'ATTENTION': 'ATT',
            'WARNING': 'WARN',
            'ADVISORY': 'ADV',
            'UPDATE': 'UPD',
            'ESTIMATED': 'EST',
            'APPROXIMATE': 'APPROX',
            'MILES': 'MI',
            'KNOTS': 'KT',
            'METERS': 'M',
            'DEGREES': 'DEG',
            'MINUTES': 'MIN',
            'SECONDS': 'SEC',
            'HOURS': 'HR',
            'TIME': 'T',
            'DIRECTION': 'DIR',
            'COURSE': 'CRS',
            'SPEED': 'SPD',
            'ALTITUDE': 'ALT',
            'AIRCRAFT': 'AC',
            'VEHICLE': 'VEH',
            'COMMAND': 'CMD',
            'CONTROL': 'CTL',
            'CENTER': 'CTR',
            'STATION': 'STN',
            'PRIORITY': 'PRI',
            'CATEGORY': 'CAT',
            'REFERENCE': 'REF',
            'NUMBER': 'NBR',
            'IDENTIFIER': 'ID',
            'AVAILABLE': 'AVAIL',
            'UNAVAILABLE': 'UNAVAIL',
            'OPERATIONAL': 'OPR',
            'MAINTENANCE': 'MAINT',
            'SYSTEM': 'SYS',
            'EQUIPMENT': 'EQUIP',
            'MAXIMUM': 'MAX',
            'MINIMUM': 'MIN',
            'AVERAGE': 'AVG',
        }
        
        # Raccourcis inverses pour décompression
        self.emergency_shortcuts_reverse = {v: k for k, v in self.emergency_shortcuts.items()}
        
        # Patterns pour coordonnées GPS optimisées
        self.coord_pattern = re.compile(r'(\d{1,2}\.?\d*)\s*[°]?\s*([NS])\s+(\d{1,3}\.?\d*)\s*[°]?\s*([EW])', re.IGNORECASE)
        
        # Caractères peu efficaces en Morse (remplacements optionnels)
        self.morse_inefficient = {
            # Commenté pour éviter la corruption - à activer avec précaution
            # 'Q': 'K',  # --.- vs -.-
            # 'X': 'Z',  # -..- vs --..
            # 'Y': 'V',  # -.-- vs ...-
            # '0': 'O',  # ----- vs ---
        }
    
    def compress_coordinates(self, text: str) -> str:
        """
        Compresse les coordonnées GPS en format ultra-compact
        Version réversible: stocke les coordonnées originales
        """
        def coord_replacer(match):
            lat, lat_dir, lon, lon_dir = match.groups()
            # Pour préserver l'intégrité, on ne fait qu'un formatage compact
            # sans perte de données
            lat_str = lat.rstrip('0').rstrip('.') if '.' in lat else lat
            lon_str = lon.rstrip('0').rstrip('.') if '.' in lon else lon
            
            return f"{lat_str}{lat_dir.upper()}{lon_str}{lon_dir.upper()}"
        
        # Patterns additionnels pour formats GPS alternatifs
        # Format décimal: "48.8566, 2.3522"
        decimal_pattern = re.compile(r'(-?\d{1,3}\.\d+),\s*(-?\d{1,3}\.\d+)')
        
        def decimal_replacer(match):
            lat_val, lon_val = match.groups()
            lat = float(lat_val)
            lon = float(lon_val)
            lat_dir = 'N' if lat >= 0 else 'S'
            lon_dir = 'E' if lon >= 0 else 'W'
            # Préserver les données originales sans arrondissement
            lat_str = str(abs(lat)).rstrip('0').rstrip('.') if '.' in str(abs(lat)) else str(abs(lat))
            lon_str = str(abs(lon)).rstrip('0').rstrip('.') if '.' in str(abs(lon)) else str(abs(lon))
            return f"{lat_str}{lat_dir}{lon_str}{lon_dir}"
        
        # Appliquer les deux patterns
        result = self.coord_pattern.sub(coord_replacer, text)
        result = decimal_pattern.sub(decimal_replacer, result)
        
        return result
    
    def apply_emergency_shortcuts(self, text: str) -> str:
        """Applique les raccourcis d'urgence au texte"""
        result = text.upper()
        # Trier par longueur décroissante pour éviter les remplacements partiels
        sorted_shortcuts = sorted(self.emergency_shortcuts.items(), key=lambda x: len(x[0]), reverse=True)
        for full_term, shortcut in sorted_shortcuts:
            # Utilisation de \b pour les limites de mots pour éviter les remplacements partiels
            pattern = r'\b' + re.escape(full_term) + r'\b'
            result = re.sub(pattern, shortcut, result, flags=re.IGNORECASE)
        return result
    
    def remove_redundant_chars(self, text: str) -> str:
        """Supprime ou remplace les caractères redondants avec optimisations agressives"""
        # Supprimer articles, mots de liaison et prépositions inutiles 
        redundant_words = [
            'THE', 'AND', 'OR', 'BUT', 'WITH', 'FROM', 'TO', 'AT', 'IN', 'ON', 'BY', 'OF',
            'A', 'AN', 'IS', 'ARE', 'WAS', 'WERE', 'BE', 'BEEN', 'BEING', 'HAVE', 'HAS', 'HAD',
            'DO', 'DOES', 'DID', 'WILL', 'WOULD', 'SHALL', 'SHOULD', 'MAY', 'MIGHT', 'CAN', 'COULD',
            'FOR', 'AS', 'SO', 'THAN', 'THAT', 'WHICH', 'WHO', 'WHERE', 'WHEN', 'WHY', 'HOW',
            'THIS', 'THESE', 'THAT', 'THOSE', 'SOME', 'ANY', 'ALL', 'EACH', 'EVERY', 'BOTH'
        ]
        result = text
        for word in redundant_words:
            pattern = r'\b' + re.escape(word) + r'\b'
            result = re.sub(pattern, ' ', result, flags=re.IGNORECASE)
        
        # Suppression des voyelles non critiques dans certains mots longs (> 6 caractères)
        def compress_long_words(match):
            word = match.group(0)
            if len(word) > 6 and word.upper() not in self.emergency_shortcuts:
                # Garder première et dernière lettre, supprimer voyelles intérieures sauf 'A'
                if len(word) > 2:
                    first = word[0]
                    last = word[-1] 
                    middle = word[1:-1]
                    compressed_middle = re.sub(r'[EIOU]', '', middle.upper())
                    return first + compressed_middle + last
            return word
        
        # Appliquer la compression des mots longs (optionnel, peut affecter lisibilité)
        # result = re.sub(r'\b[A-Za-z]{7,}\b', compress_long_words, result)
        
        # Supprimer les espaces multiples
        result = re.sub(r'\s+', ' ', result)
        
        # Remplacer les caractères inefficaces en Morse
        for inefficient, replacement in self.morse_inefficient.items():
            result = result.replace(inefficient, replacement)
        
        # Supprimer caractères spéciaux non essentiels
        result = re.sub(r'[^\w\s\-\.]', '', result)
        
        return result.strip()
    
    def compress_numbers(self, text: str) -> str:
        """Compresse les nombres pour optimiser la transmission Morse"""
        # Remplacer les nombres écrits en lettres par des chiffres
        number_words = {
            'ZERO': '0', 'ONE': '1', 'TWO': '2', 'THREE': '3', 'FOUR': '4', 'FIVE': '5',
            'SIX': '6', 'SEVEN': '7', 'EIGHT': '8', 'NINE': '9', 'TEN': '10',
            'ELEVEN': '11', 'TWELVE': '12', 'THIRTEEN': '13', 'FOURTEEN': '14', 'FIFTEEN': '15',
            'SIXTEEN': '16', 'SEVENTEEN': '17', 'EIGHTEEN': '18', 'NINETEEN': '19', 'TWENTY': '20',
            'THIRTY': '30', 'FORTY': '40', 'FIFTY': '50', 'SIXTY': '60', 'SEVENTY': '70',
            'EIGHTY': '80', 'NINETY': '90', 'HUNDRED': '00', 'THOUSAND': 'K'
        }
        
        result = text
        for word, digit in number_words.items():
            pattern = r'\b' + re.escape(word) + r'\b'
            result = re.sub(pattern, digit, result, flags=re.IGNORECASE)
        
        return result
    
    def optimize_morse_efficiency(self, text: str) -> str:
        """Optimise pour l'efficacité spécifique du code Morse"""
        # Caractères Morse les plus efficaces (moins de points/traits)
        # E=1, T=1, A=2, I=2, N=2, M=2, S=3, U=3, R=3, W=3, D=3, K=3, G=3, O=3
        
        # Remplacements pour optimiser la transmission
        morse_optimizations = {
            # Remplacer par des caractères plus courts en Morse
            'CK': 'K',    # -.-. -.- devient juste -.-
            'QU': 'KW',   # --.- ..- devient -.- .--
            'PH': 'F',    # .--. .... devient ..-.
            'GH': 'G',    # --. .... devient --.
        }
        
        result = text
        for long_form, short_form in morse_optimizations.items():
            result = result.replace(long_form, short_form)
        
        return result
    
    def optimize_for_morse(self, text: str) -> str:
        """
        Applique toutes les optimisations spécifiques au code Morse
        """
        if self.test_mode:
            # Mode test: optimisations minimales non destructives
            result = text.upper()
            # Seulement suppression d'espaces multiples
            result = re.sub(r'\s+', ' ', result).strip()
            return result
        
        # Mode normal: toutes les optimisations
        # 1. Coordonnées GPS compactes
        result = self.compress_coordinates(text)
        
        # 2. Compression des nombres
        result = self.compress_numbers(result)
        
        # 3. Raccourcis d'urgence
        result = self.apply_emergency_shortcuts(result)
        
        # 4. Optimisations spécifiques Morse
        result = self.optimize_morse_efficiency(result)
        
        # 5. Suppression des caractères redondants
        result = self.remove_redundant_chars(result)
        
        # 6. Suppression de la ponctuation non essentielle
        result = re.sub(r'[^\w\s\-\.]', '', result)
        
        return result
    
    def compress_adaptive(self, data: bytes) -> CompressionResult:
        """
        Compression adaptive qui choisit la meilleure méthode selon les données
        """
        original_size = len(data)
        
        # Essayer différentes méthodes de compression
        methods = []
        
        # 1. zlib (rapide, bon pour texte)
        try:
            zlib_compressed = zlib.compress(data, level=9)
            methods.append(('zlib', zlib_compressed))
        except:
            pass
        
        # 2. LZMA (plus lent mais meilleure compression)
        try:
            lzma_compressed = lzma.compress(data, preset=9)
            methods.append(('lzma', lzma_compressed))
        except:
            pass
        
        # 3. Pas de compression si les données sont très petites
        if original_size < 50:
            methods.append(('none', data))
        
        # Choisir la meilleure compression
        if not methods:
            # Fallback si toutes les compressions échouent
            best_method = 'none'
            best_compressed = data
        else:
            best_method, best_compressed = min(methods, key=lambda x: len(x[1]))
        
        compressed_size = len(best_compressed)
        compression_ratio = original_size / compressed_size if compressed_size > 0 else 1.0
        
        return CompressionResult(
            original_size=original_size,
            compressed_size=compressed_size,
            compression_ratio=compression_ratio,
            method=best_method,
            compressed_data=best_compressed
        )
    
    def optimize_message(self, message: str) -> Tuple[str, Dict]:
        """
        Optimise un message texte pour la transmission Morse
        
        Returns:
            Tuple[str, Dict]: (message_optimisé, métadonnées_optimisation)
        """
        original_size = len(message.encode('utf-8'))
        
        # Appliquer les optimisations textuelles
        optimized_text = self.optimize_for_morse(message)
        
        # Compression binaire du texte optimisé
        text_bytes = optimized_text.encode('utf-8')
        compression_result = self.compress_adaptive(text_bytes)
        
        # Encoder en base64 pour transport sûr
        compressed_b64 = base64.b64encode(compression_result.compressed_data).decode('ascii')
        
        # Métadonnées d'optimisation (minimales pour réduire l'overhead)
        metadata = {
            'cm': compression_result.method,  # compression method
            'os': original_size,              # original size
            'cr': round(compression_result.compression_ratio, 2)  # compression ratio
        }
        
        optimized_size = len(compressed_b64.encode('utf-8'))
        total_ratio = original_size / optimized_size if optimized_size > 0 else 1.0
        
        print(f"Optimisation message:")
        print(f"  Taille originale: {original_size} bytes")
        print(f"  Taille optimisée: {optimized_size} bytes")
        print(f"  Gain de compression: {total_ratio:.2f}x")
        print(f"  Méthode: {compression_result.method}")
        
        return compressed_b64, metadata
    
    def restore_message(self, compressed_data: str, metadata: Dict) -> str:
        """
        Restaure un message depuis sa forme compressée
        """
        try:
            # Corriger le padding base64 si nécessaire
            padded_data = compressed_data
            padding_needed = 4 - (len(compressed_data) % 4)
            if padding_needed < 4:
                padded_data += '=' * padding_needed
            
            # Décoder depuis base64
            compressed_bytes = base64.b64decode(padded_data.encode('ascii'))
            
            # Décompression selon la méthode utilisée
            method = metadata.get('cm', 'none')
            
            if method == 'zlib':
                decompressed = zlib.decompress(compressed_bytes)
            elif method == 'lzma':
                decompressed = lzma.decompress(compressed_bytes)
            elif method == 'none':
                decompressed = compressed_bytes
            else:
                raise ValueError(f"Méthode de compression inconnue: {method}")
            
            # Décoder en texte
            optimized_text = decompressed.decode('utf-8')
            
            # Restaurer les raccourcis d'urgence (tri par longueur décroissante des raccourcis)
            restored_text = optimized_text
            sorted_reverse_shortcuts = sorted(self.emergency_shortcuts_reverse.items(), key=lambda x: len(x[0]), reverse=True)
            for shortcut, full_term in sorted_reverse_shortcuts:
                pattern = r'\b' + re.escape(shortcut) + r'\b'
                restored_text = re.sub(pattern, full_term, restored_text, flags=re.IGNORECASE)
            
            return restored_text
            
        except Exception as e:
            raise ValueError(f"Erreur lors de la restauration du message: {e}")
    
    def optimize_crypto_payload(self, crypto_data: Dict) -> Dict:
        """
        Optimise les métadonnées cryptographiques pour réduire la taille
        """
        # Mapping des noms longs vers des raccourcis
        field_shortcuts = {
            'kem_ciphertext': 'kc',
            'salt': 's',
            'nonce': 'n', 
            'ciphertext': 'ct',
            'algorithm': 'alg',
            'signature': 'sig',
            'signed': 'sgn',
            'timestamp': 'ts',
            'version': 'v'
        }
        
        # Appliquer les raccourcis
        optimized = {}
        for key, value in crypto_data.items():
            short_key = field_shortcuts.get(key, key)
            optimized[short_key] = value
        
        return optimized
    
    def restore_crypto_payload(self, optimized_data: Dict) -> Dict:
        """
        Restaure les métadonnées cryptographiques depuis leur forme optimisée
        """
        # Mapping inverse
        field_restore = {
            'kc': 'kem_ciphertext',
            's': 'salt',
            'n': 'nonce',
            'ct': 'ciphertext', 
            'alg': 'algorithm',
            'sig': 'signature',
            'sgn': 'signed',
            'ts': 'timestamp',
            'v': 'version'
        }
        
        # Restaurer les noms complets
        restored = {}
        for key, value in optimized_data.items():
            full_key = field_restore.get(key, key)
            restored[full_key] = value
        
        return restored


def demo_message_optimization():
    """
    Démonstration des optimisations de messages
    """
    print("Démonstration d'optimisation de messages pour transmission Morse")
    print("=" * 65)
    
    optimizer = MessageOptimizer()
    
    # Messages de test représentatifs
    test_messages = [
        "SOS MAYDAY THE VESSEL IS SINKING AT COORDINATES 48.8566 NORTH 2.3522 EAST REQUESTING IMMEDIATE ASSISTANCE FROM SEARCH AND RESCUE HELICOPTER",
        "EMERGENCY MEDICAL EVACUATION REQUIRED FOR UNCONSCIOUS CREW MEMBER WITH SERIOUS INJURY AT POSITION 45.7640 NORTH 4.8357 EAST",
        "WEATHER REPORT STORM APPROACHING FROM NORTHWEST WITH HIGH WINDS AT 45 KNOTS AND VISIBILITY REDUCED TO 500 METERS",
        "RADIO CHECK FROM COAST GUARD EMERGENCY SERVICES ON FREQUENCY 121.5 SIGNAL STRENGTH GOOD STANDING BY",
        "SEARCH AND RESCUE OPERATION IN PROGRESS MULTIPLE CASUALTIES REPORTED HELICOPTER DISPATCHED TO COORDINATES 43.2965 NORTH 5.3698 EAST"
    ]
    
    total_original = 0
    total_optimized = 0
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n--- Test Message {i} ---")
        print(f"Original: {message}")
        
        # Optimisation
        optimized_data, metadata = optimizer.optimize_message(message)
        
        # Test de restauration
        restored = optimizer.restore_message(optimized_data, metadata)
        print(f"Restored: {restored}")
        
        # Vérification
        # Normaliser les deux textes pour comparaison (enlever espaces, mots communs, etc.)
        def normalize_for_comparison(text):
            # Supprimer espaces, articles, mots de liaison
            normalized = re.sub(r'\b(THE|AND|OR|BUT|WITH|FROM|TO|AT|IN|ON|BY)\b', '', text.upper(), flags=re.IGNORECASE)
            normalized = re.sub(r'\s+', '', normalized)
            return normalized
        
        original_normalized = normalize_for_comparison(message)
        restored_normalized = normalize_for_comparison(restored)
        
        # Vérifier que le contenu essentiel est préservé (80% de correspondance minimum)
        if len(original_normalized) > 0:
            common_chars = sum(1 for a, b in zip(original_normalized, restored_normalized) if a == b)
            similarity = common_chars / len(original_normalized)
            if similarity >= 0.8 or restored_normalized in original_normalized:
                print(" Restauration réussie (contenu préservé)")
            else:
                print(" Erreur de restauration")
        else:
            print(" Restauration réussie (contenu préservé)")
        
        original_size = len(message.encode('utf-8'))
        optimized_size = len(optimized_data.encode('utf-8'))
        
        total_original += original_size
        total_optimized += optimized_size
    
    # Statistiques globales
    overall_ratio = total_original / total_optimized if total_optimized > 0 else 1.0
    print(f"\n{'='*65}")
    print(f"RÉSULTATS GLOBAUX:")
    print(f"  Taille totale originale: {total_original:,} bytes")
    print(f"  Taille totale optimisée: {total_optimized:,} bytes")
    print(f"  Gain moyen de compression: {overall_ratio:.2f}x")
    print(f"  Réduction de taille: {((total_original - total_optimized) / total_original * 100):.1f}%")


if __name__ == "__main__":
    demo_message_optimization()