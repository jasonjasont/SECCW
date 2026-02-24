#!/usr/bin/env python

"""
MsgToCypher Post-Quantum Edition

Version améliorée avec support des algorithmes post-quantiques:
- Compatible avec l'ancien système AES-256 (transition progressive)  
- Support des algorithmes Kyber + ChaCha20-Poly1305 + Dilithium
- Mode hybride pour assurer la compatibilité pendant la transition

Usage:
  python MsgToCypherPQ.py <message>                    # Génération aléatoire (AES)
  python MsgToCypherPQ.py enc <msg> <key> <iv>        # Chiffrement AES legacy
  python MsgToCypherPQ.py dec <cipher> <key> <iv>     # Déchiffrement AES legacy
  python MsgToCypherPQ.py pq-keygen                   # Génération clés post-quantiques
  python MsgToCypherPQ.py pq-enc <msg> <pub_key>      # Chiffrement post-quantique
  python MsgToCypherPQ.py pq-dec <encrypted> <sec_key> # Déchiffrement post-quantique
"""

import secrets
import sys
import json
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

try:
    from PostQuantumCrypto import PostQuantumSecCW
    PQ_AVAILABLE = True
except ImportError:
    PQ_AVAILABLE = False

# ============================================================================
# FONCTIONS AES LEGACY (compatibilité avec l'ancien système)
# ============================================================================

def chiffre_message_aes(cle, iv, message):
    """Chiffrement AES-256-CBC (méthode legacy)"""
    padder = padding.PKCS7(128).padder()
    message = message.encode()
    message = padder.update(message) + padder.finalize()
    cipher = Cipher(algorithms.AES(cle), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ct = encryptor.update(message) + encryptor.finalize()
    return ct

def dechiffre_message_aes(cle, iv, ct):
    """Déchiffrement AES-256-CBC (méthode legacy)"""
    cipher = Cipher(algorithms.AES(cle), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    message = decryptor.update(ct) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    message = unpadder.update(message) + unpadder.finalize()
    return message.decode()

# ============================================================================
# FONCTIONS POST-QUANTIQUES
# ============================================================================

def generate_pq_keypair():
    """Génère une paire de clés post-quantiques (Kyber + Dilithium)"""
    if not PQ_AVAILABLE:
        print(" Cryptographie post-quantique non disponible")
        print("   Installation: pip install pqcrypto")
        return None
    
    pq = PostQuantumSecCW()
    
    # Génération des clés Kyber (pour l'échange de clés)
    kyber_pub, kyber_sec = pq.generate_kyber_keypair()
    
    # Génération des clés Dilithium (pour les signatures)
    dilithium_pub, dilithium_sec = pq.generate_dilithium_keypair()
    
    # Création des fichiers de clés
    keypair_data = {
        "type": "SecCW-PostQuantum-Keypair",
        "version": "1.0",
        "kyber": {
            "public": kyber_pub.hex(),
            "secret": kyber_sec.hex()
        },
        "dilithium": {
            "public": dilithium_pub.hex(), 
            "secret": dilithium_sec.hex()
        },
        "algorithms": {
            "kem": "Kyber-1024",
            "signature": "Dilithium-5",
            "cipher": "ChaCha20-Poly1305"
        }
    }
    
    return keypair_data

def save_keypair(keypair_data, filename_prefix="seccw_pq"):
    """Sauvegarde les clés dans des fichiers séparés (publique/privée)"""
    
    # Clé publique (peut être partagée)
    public_data = {
        "type": "SecCW-PostQuantum-PublicKey",
        "version": keypair_data["version"],
        "kyber_public": keypair_data["kyber"]["public"],
        "dilithium_public": keypair_data["dilithium"]["public"],
        "algorithms": keypair_data["algorithms"]
    }
    
    # Clé privée (doit rester secrète)
    secret_data = {
        "type": "SecCW-PostQuantum-SecretKey", 
        "version": keypair_data["version"],
        "kyber_secret": keypair_data["kyber"]["secret"],
        "dilithium_secret": keypair_data["dilithium"]["secret"],
        "algorithms": keypair_data["algorithms"]
    }
    
    pub_file = f"{filename_prefix}_public.json"
    sec_file = f"{filename_prefix}_secret.json"
    
    with open(pub_file, 'w') as f:
        json.dump(public_data, f, indent=2)
    
    with open(sec_file, 'w') as f:
        json.dump(secret_data, f, indent=2)
    
    # Sécurisation du fichier de clé privée (permissions restrictives)
    os.chmod(sec_file, 0o600)
    
    print(f"Clé publique sauvée: {pub_file}")
    print(f"Clé privée sauvée: {sec_file} (permissions 600)")
    print(f"Taille clé publique Kyber: {len(public_data['kyber_public'])//2} bytes")
    print(f"Taille clé publique Dilithium: {len(public_data['dilithium_public'])//2} bytes")

def load_public_key(filename):
    """Charge une clé publique depuis un fichier"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"ERREUR: Fichier de clé publique introuvable: {filename}")
        return None
    except json.JSONDecodeError:
        print(f"ERREUR: Format de clé publique invalide: {filename}")
        return None

def load_secret_key(filename):
    """Charge une clé privée depuis un fichier"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"ERREUR: Fichier de clé privée introuvable: {filename}")
        return None
    except json.JSONDecodeError:
        print(f"ERREUR: Format de clé privée invalide: {filename}")
        return None

def encrypt_message_pq(message, public_key_file):
    """Chiffre un message avec cryptographie post-quantique"""
    if not PQ_AVAILABLE:
        print("ERREUR: Cryptographie post-quantique non disponible")
        return None
    
    # Chargement de la clé publique
    pub_key_data = load_public_key(public_key_file)
    if not pub_key_data:
        return None
    
    pq = PostQuantumSecCW()
    kyber_pub = bytes.fromhex(pub_key_data["kyber_public"])
    
    # Chiffrement (sans signature pour cette version simplifiée)
    encrypted = pq.encrypt_message_pq(message, kyber_pub)
    
    # Ajout des métadonnées
    encrypted["timestamp"] = secrets.randbelow(1000000)  # Timestamp obfusqué
    encrypted["version"] = "1.0"
    
    return encrypted

def decrypt_message_pq(encrypted_data, secret_key_file):
    """Déchiffre un message avec cryptographie post-quantique"""
    if not PQ_AVAILABLE:
        print("ERREUR: Cryptographie post-quantique non disponible")
        return None
        
    # Chargement de la clé privée
    sec_key_data = load_secret_key(secret_key_file)
    if not sec_key_data:
        return None
    
    pq = PostQuantumSecCW()
    kyber_sec = bytes.fromhex(sec_key_data["kyber_secret"])
    
    # Déchiffrement
    decrypted = pq.decrypt_message_pq(encrypted_data, kyber_sec)
    return decrypted

# ============================================================================
# INTERFACE LIGNE DE COMMANDE
# ============================================================================

def print_usage():
    """Affiche l'aide d'utilisation"""
    print("SecCW - Cryptographie Hybride (Legacy + Post-Quantique)")
    print("="*55)
    print("\nCHIFFREMENT LEGACY (AES-256-CBC):")
    print("  Génération aléatoire:")
    print("    python MsgToCypherPQ.py <message>")
    print("  Chiffrement:")  
    print("    python MsgToCypherPQ.py enc <msg> <key_hex> <iv_hex>")
    print("  Déchiffrement:")
    print("    python MsgToCypherPQ.py dec <cipher_hex> <key_hex> <iv_hex>")
    
    print("\nCHIFFREMENT POST-QUANTIQUE:")
    print("  Génération de clés:")
    print("    python MsgToCypherPQ.py pq-keygen [prefix]")
    print("  Chiffrement:")
    print("    python MsgToCypherPQ.py pq-enc <message> <public_key.json>")
    print("  Déchiffrement:")
    print("    python MsgToCypherPQ.py pq-dec <encrypted.json> <secret_key.json>")
    
    print("\nEXEMPLES:")
    print("  # Génération de clés post-quantiques")
    print("  python MsgToCypherPQ.py pq-keygen alice")
    print("  # Chiffrement post-quantique")  
    print('  python MsgToCypherPQ.py pq-enc "SOS MAYDAY" alice_public.json > msg_encrypted.json')
    print("  # Déchiffrement post-quantique")
    print("  python MsgToCypherPQ.py pq-dec msg_encrypted.json alice_secret.json")
    
    if not PQ_AVAILABLE:
        print("\nATTENTION: Cryptographie post-quantique non disponible")
        print("   Installation requise: pip install pqcrypto")

def main():
    """Fonction principale"""
    
    # Pas d'arguments - affichage de l'aide
    if len(sys.argv) == 1:
        print_usage()
        return
    
    # Commandes post-quantiques
    if sys.argv[1] == "pq-keygen":
        prefix = sys.argv[2] if len(sys.argv) > 2 else "seccw_pq"
        keypair = generate_pq_keypair()
        if keypair:
            save_keypair(keypair, prefix)
        return
    
    if sys.argv[1] == "pq-enc" and len(sys.argv) == 4:
        message = sys.argv[2]
        pub_key_file = sys.argv[3]
        encrypted = encrypt_message_pq(message, pub_key_file)
        if encrypted:
            print(json.dumps(encrypted, indent=2))
        return
    
    if sys.argv[1] == "pq-dec" and len(sys.argv) == 4:
        encrypted_file = sys.argv[2]
        sec_key_file = sys.argv[3]
        
        try:
            with open(encrypted_file, 'r') as f:
                encrypted_data = json.load(f)
        except:
            # Si ce n'est pas un fichier, essayer de parser comme JSON direct
            try:
                encrypted_data = json.loads(sys.argv[2])
            except:
                print("ERREUR: Format de données chiffrées invalide")
                return
        
        decrypted = decrypt_message_pq(encrypted_data, sec_key_file)
        if decrypted:
            print(f"Message: {decrypted}")
        return
    
    # Commandes legacy (AES)
    if len(sys.argv) == 2:
        # Génération aléatoire AES
        m = sys.argv[1]
        k = secrets.token_bytes(32)
        i = secrets.token_bytes(16)
        c = chiffre_message_aes(k, i, m)
        print("=== CHIFFREMENT AES-256-CBC (LEGACY) ===")
        print("ATTENTION: AES n'est PAS résistant aux attaques quantiques")
        print(f"key: {k.hex().upper()}")
        print(f"iv: {i.hex().upper()}")
        print(f"cipherText: {c.hex().upper()}")
        print("Prochains IV suggérés:")
        [print(f"next iv: {secrets.token_bytes(16).hex().upper()}") for _ in range(4)]
        return
        
    if len(sys.argv) == 5:
        if sys.argv[1] == 'enc':
            m = sys.argv[2]
            k = bytes.fromhex(sys.argv[3])
            i = bytes.fromhex(sys.argv[4])
            c = chiffre_message_aes(k, i, m)
            print("=== CHIFFREMENT AES-256-CBC (LEGACY) ===")
            print(f"key: {k.hex().upper()}")
            print(f"iv: {i.hex().upper()}")
            print(f"cipherText: {c.hex().upper()}")
        elif sys.argv[1] == 'dec':
            c = bytes.fromhex(sys.argv[2])
            k = bytes.fromhex(sys.argv[3])
            i = bytes.fromhex(sys.argv[4])
            m = dechiffre_message_aes(k, i, c)
            print(f"message: {m}")
        return
    
    # Commande invalide
    print("ERREUR: Arguments invalides")
    print_usage()

if __name__ == "__main__":
    main()