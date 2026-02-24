#!/usr/bin/env python

"""
MsgToCypherCompact - Version Optimisée pour Transmissions Morse

Version ultra-optimisée du système de chiffrement SecCW spécialement conçue
pour maximiser l'efficacité des transmissions en code Morse.

Fonctionnalités:
- Compression automatique des messages avant chiffrement
- Optimisation spécifique aux communications d'urgence
- Réduction drastique des métadonnées cryptographiques
- Mode transmission d'urgence ultra-rapide
- Compatible avec la cryptographie post-quantique

Usage optimisé:
  python MsgToCypherCompact.py emergency <message> <pub_key>   # Mode urgence
  python MsgToCypherCompact.py compact <message> <pub_key>     # Mode compact
  python MsgToCypherCompact.py decode <encrypted> <sec_key>    # Décodage
"""

import sys
import os
import json
import secrets
import tempfile
from pathlib import Path

# Imports locaux
try:
    from PostQuantumCrypto import PostQuantumSecCW
    from MessageOptimizer import MessageOptimizer
    from MsgToCypherPQ import load_public_key, load_secret_key
    PQ_AVAILABLE = True
except ImportError as e:
    print(f"ERREUR: Modules requis manquants - {e}")
    PQ_AVAILABLE = False


class CompactCrypto:
    """
    Version ultra-compacte du système cryptographique pour transmissions d'urgence
    """
    
    def __init__(self):
        if not PQ_AVAILABLE:
            raise ImportError("Modules cryptographiques non disponibles")
        
        self.pq = PostQuantumSecCW(enable_compression=True)
        self.optimizer = MessageOptimizer()
    
    def encrypt_emergency(self, message: str, public_key_file: str) -> str:
        """
        Chiffrement ultra-optimisé pour transmissions d'urgence
        
        Optimisations:
        - Message compressé avec raccourcis d'urgence
        - Métadonnées minimales
        - Format compact pour Morse
        """
        # Chargement de la clé publique
        pub_key_data = load_public_key(public_key_file)
        if not pub_key_data:
            raise ValueError(f"Impossible de charger la clé: {public_key_file}")
        
        kyber_pub = bytes.fromhex(pub_key_data["kyber_public"])
        
        # Chiffrement avec compression maximale
        encrypted = self.pq.encrypt_message_pq(message, kyber_pub)
        
        # Format ultra-compact pour transmission Morse
        compact_payload = self._create_compact_payload(encrypted)
        
        return compact_payload
    
    def decrypt_emergency(self, compact_payload: str, secret_key_file: str) -> str:
        """
        Déchiffrement des messages compacts d'urgence
        """
        # Chargement de la clé privée
        sec_key_data = load_secret_key(secret_key_file)
        if not sec_key_data:
            raise ValueError(f"Impossible de charger la clé: {secret_key_file}")
        
        kyber_sec = bytes.fromhex(sec_key_data["kyber_secret"])
        
        # Restauration du format standard depuis le compact
        encrypted_data = self._restore_from_compact(compact_payload)
        
        # Déchiffrement avec décompression
        decrypted = self.pq.decrypt_message_pq(encrypted_data, kyber_sec)
        
        return decrypted
    
    def _create_compact_payload(self, encrypted_data: dict) -> str:
        """
        Crée un payload ultra-compact pour transmission Morse
        Format: VERSION|KEM|SALT|NONCE|CIPHER|[COMPRESSION_INFO]
        """
        try:
            # Extraction des champs essentiels avec noms courts
            kc = encrypted_data.get('kc', encrypted_data.get('kem_ciphertext', ''))
            s = encrypted_data.get('s', encrypted_data.get('salt', ''))
            n = encrypted_data.get('n', encrypted_data.get('nonce', ''))
            ct = encrypted_data.get('ct', encrypted_data.get('ciphertext', ''))
            
            # Version compacte (1 caractère)
            version = 'C'  # Compact version
            
            # Informations de compression (optionnelles)
            comp_info = ''
            if encrypted_data.get('compressed', False):
                opt_meta = encrypted_data.get('opt_meta', {})
                # Encoder les métadonnées de compression de façon ultra-compacte
                method = opt_meta.get('cm', 'none')[:1].upper()  # Premier caractère seulement
                comp_info = f"{method}"
            
            # Assembly du payload compact avec séparateurs minimaux
            compact_parts = [version, kc, s, n, ct]
            if comp_info:
                compact_parts.append(comp_info)
            
            compact_payload = '|'.join(compact_parts)
            
            # Affichage des statistiques
            original_size = len(json.dumps(encrypted_data).encode('utf-8'))
            compact_size = len(compact_payload.encode('utf-8'))
            compression_ratio = original_size / compact_size if compact_size > 0 else 1.0
            
            print(f"Optimisation transmission Morse:")
            print(f"  Format standard: {original_size} bytes")
            print(f"  Format compact: {compact_size} bytes")
            print(f"  Gain compact: {compression_ratio:.2f}x")
            
            return compact_payload
            
        except Exception as e:
            raise ValueError(f"Erreur création payload compact: {e}")
    
    def _restore_from_compact(self, compact_payload: str) -> dict:
        """
        Restaure le format cryptographique standard depuis le format compact
        """
        try:
            parts = compact_payload.split('|')
            
            if len(parts) < 5:
                raise ValueError("Format compact invalide")
            
            version = parts[0]
            if version != 'C':
                raise ValueError(f"Version compact non supportée: {version}")
            
            # Restoration des champs cryptographiques
            encrypted_data = {
                'kc': parts[1],           # kem_ciphertext
                's': parts[2],            # salt
                'n': parts[3],            # nonce
                'ct': parts[4],           # ciphertext
                'sgn': False,             # signed
                'alg': 'Kyber1024+ChaCha20-Poly1305'
            }
            
            # Restauration des infos de compression si présentes
            if len(parts) > 5:
                comp_method_char = parts[5]
                method_map = {
                    'Z': 'zlib',
                    'L': 'lzma',
                    'N': 'none'
                }
                method = method_map.get(comp_method_char.upper(), 'none')
                encrypted_data['compressed'] = True
                encrypted_data['opt_meta'] = {'cm': method}
            else:
                encrypted_data['compressed'] = False
            
            return encrypted_data
            
        except Exception as e:
            raise ValueError(f"Erreur restauration format compact: {e}")


def create_emergency_transmission(message: str, public_key_file: str, output_file: str = None):
    """
    Crée une transmission d'urgence complètement optimisée
    """
    print("CRÉATION TRANSMISSION D'URGENCE")
    print("=" * 50)
    
    crypto = CompactCrypto()
    
    # Chiffrement compact
    compact_encrypted = crypto.encrypt_emergency(message, public_key_file)
    
    # Sauvegarde si fichier de sortie spécifié
    if output_file:
        with open(output_file, 'w') as f:
            f.write(compact_encrypted)
        print(f"Transmission sauvée: {output_file}")
    else:
        print("PAYLOAD COMPACT POUR TRANSMISSION:")
        print(compact_encrypted)
    
    return compact_encrypted


def decode_emergency_transmission(encrypted_file: str, secret_key_file: str):
    """
    Décode une transmission d'urgence
    """
    print("DÉCODAGE TRANSMISSION D'URGENCE")
    print("=" * 50)
    
    crypto = CompactCrypto()
    
    # Lecture du payload compact
    if os.path.exists(encrypted_file):
        with open(encrypted_file, 'r') as f:
            compact_payload = f.read().strip()
    else:
        # Traiter comme payload direct
        compact_payload = encrypted_file
    
    # Déchiffrement
    try:
        decrypted_message = crypto.decrypt_emergency(compact_payload, secret_key_file)
        print(f"MESSAGE DÉCODÉ:")
        print(f"  {decrypted_message}")
        return decrypted_message
        
    except Exception as e:
        print(f"ERREUR DE DÉCODAGE: {e}")
        return None


def morse_transmission_workflow(message: str, public_key_file: str, speed_mode: str = 'emergency'):
    """
    Workflow complet optimisé pour transmission Morse d'urgence
    """
    print("WORKFLOW TRANSMISSION MORSE OPTIMISÉE")
    print("=" * 50)
    
    # 1. Chiffrement ultra-compact
    compact_encrypted = create_emergency_transmission(message, public_key_file)
    
    # 2. Estimation du temps de transmission
    # Approximation: 1 caractère hexadécimal = ~4 bits = ~4-6 symboles Morse
    morse_symbols_estimate = len(compact_encrypted) * 5
    
    # Vitesse Morse selon le mode
    speeds = {
        'emergency': 25,  # WPM (mots par minute)
        'fast': 20,
        'normal': 15
    }
    
    wpm = speeds.get(speed_mode, 20)
    # 1 WPM ≈ 5 caractères/seconde en Morse
    transmission_time = morse_symbols_estimate / (wpm * 5)
    
    print(f"Estimation transmission Morse:")
    print(f"  Payload: {len(compact_encrypted)} caractères")
    print(f"  Symboles Morse estimés: ~{morse_symbols_estimate}")
    print(f"  Vitesse: {wpm} WPM (mode {speed_mode})")
    print(f"  Durée estimée: ~{transmission_time:.1f} secondes")
    
    return compact_encrypted, transmission_time


def print_usage():
    """Affiche l'aide d'utilisation"""
    print("MsgToCypherCompact - Transmissions Morse Ultra-Optimisées")
    print("=" * 60)
    print("")
    print("MODES DE FONCTIONNEMENT:")
    print("  emergency <message> <public_key.json>")
    print("    → Transmission d'urgence ultra-compacte")
    print("")
    print("  compact <message> <public_key.json> [output_file]")
    print("    → Transmission compacte avec sauvegarde optionnelle")
    print("")
    print("  decode <encrypted_file|payload> <secret_key.json>")
    print("    → Décodage d'une transmission")
    print("")
    print("  morse <message> <public_key.json> [speed_mode]")
    print("    → Workflow complet avec estimation Morse")
    print("")
    print("EXEMPLES:")
    print("  # Urgence immédiate")
    print("  python MsgToCypherCompact.py emergency 'SOS MAYDAY VESSEL SINKING' bob_public.json")
    print("")
    print("  # Transmission avec sauvegarde")
    print("  python MsgToCypherCompact.py compact 'MEDICAL EMERGENCY' alice_public.json msg.compact")
    print("")
    print("  # Décodage")
    print("  python MsgToCypherCompact.py decode msg.compact bob_secret.json")
    print("")
    print("  # Workflow Morse complet")
    print("  python MsgToCypherCompact.py morse 'SEARCH AND RESCUE' alice_public.json emergency")


def main():
    """Fonction principale"""
    
    if not PQ_AVAILABLE:
        print("ERREUR: Système cryptographique non disponible")
        print("Installation requise: pip install pqcrypto")
        return
    
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    try:
        if command == 'emergency' and len(sys.argv) == 4:
            message = sys.argv[2]
            pub_key_file = sys.argv[3]
            create_emergency_transmission(message, pub_key_file)
            
        elif command == 'compact' and len(sys.argv) >= 4:
            message = sys.argv[2]
            pub_key_file = sys.argv[3]
            output_file = sys.argv[4] if len(sys.argv) > 4 else None
            create_emergency_transmission(message, pub_key_file, output_file)
            
        elif command == 'decode' and len(sys.argv) == 4:
            encrypted_file = sys.argv[2]
            sec_key_file = sys.argv[3]
            decode_emergency_transmission(encrypted_file, sec_key_file)
            
        elif command == 'morse' and len(sys.argv) >= 4:
            message = sys.argv[2]
            pub_key_file = sys.argv[3]
            speed_mode = sys.argv[4] if len(sys.argv) > 4 else 'emergency'
            morse_transmission_workflow(message, pub_key_file, speed_mode)
            
        else:
            print("ERREUR: Arguments invalides")
            print_usage()
            
    except Exception as e:
        print(f"ERREUR: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    if exit_code:
        sys.exit(exit_code)