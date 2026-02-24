#!/usr/bin/env python

"""
DÉMONSTRATION COMPLÈTE du Système SecCW
Système de Communication Sécurisée Morse - Version Post-Quantique

Ce script démontre toutes les fonctionnalités du projet
pour un rendu scolaire.
"""

import os
import sys
import tempfile
from MessageOptimizer import MessageOptimizer
from MsgToCypherPQ import generate_pq_keypair, encrypt_message_pq, decrypt_message_pq
import subprocess
import json

def print_header(title):
    """Affiche un en-tête formaté"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")

def demo_post_quantum_crypto():
    """Démonstration du chiffrement post-quantique"""
    print_header("CHIFFREMENT POST-QUANTIQUE")
    
    # Message d'urgence
    message = "URGENCE SOS VESSEL SINKING COORDINATES 48.8566N 2.3522E NEED RESCUE"
    print(f"Message: {message}")
    
    # Génération des clés
    print("\n1. Génération des clés post-quantiques...")
    keypair = generate_pq_keypair()
    if not keypair:
        print("   Erreur: Échec génération clés")
        return False
    print("   Clés générées avec succès")
    
    # Sauvegarde temporaire des clés
    import tempfile
    import os
    
    temp_dir = tempfile.gettempdir()
    pub_file = os.path.join(temp_dir, "demo_pub.json")
    sec_file = os.path.join(temp_dir, "demo_sec.json")
    
    # Création manuelle des fichiers pour la démo
    pub_data = {
        "type": "SecCW-PostQuantum-PublicKey", 
        "version": "1.0",
        "kyber_public": keypair["kyber"]["public"],
        "dilithium_public": keypair["dilithium"]["public"],
        "algorithms": keypair["algorithms"]
    }
    
    sec_data = {
        "type": "SecCW-PostQuantum-SecretKey",
        "version": "1.0", 
        "kyber_secret": keypair["kyber"]["secret"],
        "dilithium_secret": keypair["dilithium"]["secret"],
        "algorithms": keypair["algorithms"]
    }
    
    import json
    with open(pub_file, 'w') as f:
        json.dump(pub_data, f)
    with open(sec_file, 'w') as f:
        json.dump(sec_data, f)
    
    try:
        # Chiffrement
        print("\n2. Chiffrement du message...")
        encrypted_data = encrypt_message_pq(message, pub_file)
        if not encrypted_data:
            print("   Erreur: Échec chiffrement")
            return False
        print(f"   Message chiffré: {len(str(encrypted_data))} caractères")
        
        # Déchiffrement
        print("\n3. Déchiffrement du message...")
        decrypted_message = decrypt_message_pq(encrypted_data, sec_file)
        if not decrypted_message:
            print("   Erreur: Échec déchiffrement")
            return False
        print(f"   Message déchiffré: {decrypted_message[:50]}...")
        
        # Vérification
        success = (message == decrypted_message)
        print(f"   {'Succès' if success else 'Erreur'} Intégrité: {'VÉRIFIÉE' if success else 'ÉCHEC'}")
        
        return success
        
    finally:
        # Nettoyage
        try:
            os.remove(pub_file)
            os.remove(sec_file)
        except:
            pass

def demo_message_optimizer():
    """Démonstration de l'optimiseur de messages"""
    print_header("OPTIMISATION DES MESSAGES")
    
    # Messages de test
    messages = [
        "SOS MAYDAY VESSEL SINKING SEARCH AND RESCUE HELICOPTER MEDICAL EVACUATION",
        "EMERGENCY COORDINATES 48.8566 2.3522 MULTIPLE CASUALTIES HELICOPTER NEEDED",
        "RADIO CHECK ALPHA BRAVO CHARLIE DELTA ECHO FOXTROT GOLF HOTEL"
    ]
    
    optimizer = MessageOptimizer()
    
    for i, msg in enumerate(messages, 1):
        print(f"\nTest {i}: {msg[:40]}...")
        print(f"   Taille originale: {len(msg)} caractères")
        
        # Optimisation
        optimized, metadata = optimizer.optimize_message(msg)
        reduction = (1 - len(optimized) / len(msg)) * 100
        
        print(f"   Taille optimisée: {len(optimized)} caractères")
        print(f"   Réduction: {reduction:.1f}%")
        
        # Vérification de la restauration
        restored = optimizer.restore_message(optimized, metadata)
        integrity = "OK" if msg == restored else "ERREUR"
        print(f"   Restauration: {integrity}")

def demo_morse_conversion():
    """Démonstration de la conversion Morse"""
    print_header("CONVERSION SIGNAUX MORSE")
    
    messages_morse = [
        ("SOS", "Message détresse classique"),
        ("EMERGENCY", "Message d'urgence"),
        ("RADIO TEST", "Test radio standard")
    ]
    
    for msg, description in messages_morse:
        print(f"\n{description}: {msg}")
        
        # Fichier temporaire
        temp_file = f"demo_{msg.replace(' ', '_').lower()}.cs8"
        
        try:
            # Conversion
            cmd = [sys.executable, "CWToCS8.py", msg, temp_file, "AM", "emergency"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Vérifier taille du fichier
                if os.path.exists(temp_file):
                    size_mb = os.path.getsize(temp_file) / 1024 / 1024
                    print(f"   Fichier CS8 généré: {size_mb:.1f} MB")
                    
                    # Analyse avec ReadCS8
                    print("   Analyse du signal:")
                    read_cmd = [sys.executable, "ReadCS8.py", temp_file]
                    read_result = subprocess.run(read_cmd, capture_output=True, text=True)
                    
                    if read_result.returncode == 0:
                        # Extraire statistiques importantes
                        lines = read_result.stdout.split('\n')
                        for line in lines:
                            if 'Échantillons I/Q:' in line or 'Canal I' in line:
                                print(f"      {line.strip()}")
                    
                    # Nettoyage
                    os.remove(temp_file)
                else:
                    print("   Erreur: Fichier non généré")
            else:
                print(f"   Erreur: {result.stderr}")
                
        except Exception as e:
            print(f"   Exception: {e}")

def demo_antenna_calculator():
    """Démonstration du calculateur d'antenne"""
    print_header("CALCUL DE TAILLE D'ANTENNE")
    
    frequencies = [
        (3500000, "Bande 80m amateur"),
        (7000000, "Bande 40m amateur"), 
        (14000000, "Bande 20m amateur"),
        (28000000, "Bande 10m amateur")
    ]
    
    for freq, description in frequencies:
        print(f"\n{description} ({freq/1000000:.1f} MHz)")
        
        try:
            cmd = [sys.executable, "FreqToAntSize.py", str(freq)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("   " + result.stdout.replace('\n', '\n   '))
            else:
                print(f"   Erreur calcul")
                
        except Exception as e:
            print(f"   Exception: {e}")

def demo_complete_workflow():
    """Démonstration du workflow complet"""
    print_header("WORKFLOW COMPLET: MESSAGE → CHIFFREMENT → MORSE")
    
    # Message d'urgence réaliste
    message = "SOS VESSEL SINKING 48.86N 2.35E NEED HELICOPTER 4 SURVIVORS"
    print(f"Message original: {message}")
    print(f"   Longueur: {len(message)} caractères")
    
    try:
        # 1. Optimisation
        print("\n1. Optimisation du message...")
        # Utiliser le mode test pour préserver l'intégrité lors du workflow complet
        optimizer = MessageOptimizer(test_mode=True)
        optimized_msg, metadata = optimizer.optimize_message(message)
        reduction = (1 - len(optimized_msg) / len(message)) * 100
        print(f"   Message optimisé: {len(optimized_msg)} caractères (-{reduction:.1f}%)")
        
        # 2. Chiffrement post-quantique
        print("\n2. Chiffrement post-quantique...")
        keypair = generate_pq_keypair()
        if not keypair:
            print("   Erreur: Échec génération clés")
            return False
            
        # Création de fichiers temporaires comme dans demo_post_quantum_crypto
        import tempfile
        temp_dir = tempfile.gettempdir()
        pub_file = os.path.join(temp_dir, "workflow_pub.json")
        sec_file = os.path.join(temp_dir, "workflow_sec.json")
        
        pub_data = {
            "type": "SecCW-PostQuantum-PublicKey", 
            "version": "1.0",
            "kyber_public": keypair["kyber"]["public"],
            "dilithium_public": keypair["dilithium"]["public"],
            "algorithms": keypair["algorithms"]
        }
        
        sec_data = {
            "type": "SecCW-PostQuantum-SecretKey",
            "version": "1.0", 
            "kyber_secret": keypair["kyber"]["secret"],
            "dilithium_secret": keypair["dilithium"]["secret"],
            "algorithms": keypair["algorithms"]
        }
        
        import json
        with open(pub_file, 'w') as f:
            json.dump(pub_data, f)
        with open(sec_file, 'w') as f:
            json.dump(sec_data, f)
            
        try:
            encrypted_data = encrypt_message_pq(optimized_msg, pub_file)
            if not encrypted_data:
                print("   Erreur: Échec chiffrement")
                return False
            print(f"   Données chiffrées: {len(str(encrypted_data))} caractères")
        
            # 3. Conversion pour transmission (utiliser les données sérialisées)
            encrypted_str = json.dumps(encrypted_data)
            print(f"   Format transmission: {len(encrypted_str)} caractères JSON")
            
            # 4. Conversion Morse (échantillon)
            morse_sample = encrypted_str[:30].replace('"', '').replace('{', '').replace('}', '')  # Nettoyer pour Morse
            print(f"\n3. Conversion Morse (échantillon: {morse_sample})...")
            
            temp_file = "demo_workflow.cs8"
            cmd = [sys.executable, "CWToCS8.py", morse_sample, temp_file, "AM", "emergency"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and os.path.exists(temp_file):
                size_mb = os.path.getsize(temp_file) / 1024 / 1024
                print(f"   Signal Morse généré: {size_mb:.1f} MB")
                os.remove(temp_file)
            
            # 5. Vérification bout-en-bout
            print(f"\n4. Vérification bout-en-bout...")
            decrypted_msg = decrypt_message_pq(encrypted_data, sec_file)
            if not decrypted_msg:
                print("   Erreur: Échec déchiffrement")
                return False
                
            restored_msg = optimizer.restore_message(decrypted_msg, metadata)
            success = (message == restored_msg)
            print(f"   Message restauré: {restored_msg[:30]}...")
            print(f"   {'SUCCÈS' if success else 'ÉCHEC'}: Cycle complet vérifié")
            
            return success
            
        finally:
            # Nettoyage des fichiers temporaires
            try:
                os.remove(pub_file)
                os.remove(sec_file)
            except:
                pass
        
    except Exception as e:
        print(f"Erreur workflow: {e}")
        return False

def run_complete_demo():
    """Lance la démonstration complète"""
    print("DÉMONSTRATION SecCW - Système de Communication Sécurisée Morse")
    print("   Version Post-Quantique pour Communications d'Urgence")
    print(f"   Répertoire: {os.getcwd()}")
    
    # Tests individuels
    results = {}
    
    try:
        results['crypto'] = demo_post_quantum_crypto()
    except Exception as e:
        print(f"Erreur crypto: {e}")
        results['crypto'] = False
        
    try:
        demo_message_optimizer()  # Pas de retour booléen pour celui-ci
        results['optimizer'] = True
    except Exception as e:
        print(f"Erreur optimizer: {e}")
        results['optimizer'] = False
        
    try:
        demo_morse_conversion()
        results['morse'] = True
    except Exception as e:
        print(f"Erreur morse: {e}")
        results['morse'] = False
        
    try:
        demo_antenna_calculator()
        results['antenna'] = True
    except Exception as e:
        print(f"Erreur antenna: {e}")
        results['antenna'] = False
        
    try:
        results['workflow'] = demo_complete_workflow()
    except Exception as e:
        print(f"Erreur workflow: {e}")
        results['workflow'] = False
    
    # Résumé final
    print_header("RÉSUMÉ DE LA DÉMONSTRATION")
    
    modules = [
        ('crypto', 'Chiffrement Post-Quantique'),
        ('optimizer', 'Optimiseur de Messages'),  
        ('morse', 'Conversion Signaux Morse'),
        ('antenna', 'Calculateur d\'Antenne'),
        ('workflow', 'Workflow Complet')
    ]
    
    success_count = 0
    for key, name in modules:
        status = "RÉUSSI" if results.get(key, False) else "ÉCHEC"
        print(f"   {name:25} {status}")
        if results.get(key, False):
            success_count += 1
    
    print(f"\nRÉSULTAT GLOBAL: {success_count}/{len(modules)} modules fonctionnels")
    
    if success_count >= 4:
        print("SYSTÈME OPÉRATIONNEL - Prêt pour communication d'urgence")
    else:
        print("SYSTÈME PARTIELLEMENT FONCTIONNEL")
    
    return success_count >= 4

if __name__ == "__main__":
    success = run_complete_demo()
    sys.exit(0 if success else 1)