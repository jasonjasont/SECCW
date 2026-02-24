# Configuration Post-Quantique pour SecCW

## Vue d'ensemble

Ce document décrit l'implémentation des algorithmes cryptographiques post-quantiques dans SecCW pour sécuriser les communications contre les futures attaques d'ordinateurs quantiques.

## Algorithmes Implémentés

### 1. Kyber-1024 (ML-KEM)
- **Usage**: Échange de clés (Key Encapsulation Mechanism)
- **Niveau de sécurité**: NIST Security Level 5 (~256 bits post-quantiques)
- **Taille clé publique**: 1568 bytes
- **Taille clé privée**: 3168 bytes
- **Taille ciphertext**: 1568 bytes

### 2. Dilithium-5 (ML-DSA)  
- **Usage**: Signatures numériques
- **Niveau de sécurité**: NIST Security Level 5 (~256 bits post-quantiques)
- **Taille clé publique**: 2592 bytes
- **Taille clé privée**: 4864 bytes
- **Taille signature**: ~4595 bytes

### 3. ChaCha20-Poly1305
- **Usage**: Chiffrement authentifié symétrique
- **Avantage**: Plus résistant aux attaques quantiques que AES
- **Taille clé**: 32 bytes
- **Taille nonce**: 12 bytes



## Considérations Opérationnelles

### Avantages pour les Communications d'Urgence

1. **Sécurité Future**: Protection contre les ordinateurs quantiques
2. **Authentification**: Signatures cryptographiques intégrées
3. **Intégrité**: Chiffrement authentifié empêche les modifications
4. **Compatibilité Radio**: Optimisé pour la transmission Morse/radio

### Défis et Solutions

1. **Taille des Clés**:
   - **Problème**: Clés plus grandes que AES
   - **Solution**: Pré-distribution des clés publiques
   - **Transmission**: Utiliser des canaux séparés pour l'échange initial

2. **Performance**:
   - **Impact**: Légèrement plus lent que AES
   - **Mitigation**: Acceptable pour les communications d'urgence
   - **Optimisation**: Cache des clés dérivées

3. **Formation**:
   - **Procédures**: Nouvelles étapes de génération/distribution de clés
   - **Outils**: Interface simplifiée dans `MsgToCypherPQ.py`

## Protocole d'Échange de Clés

### Étape 1: Génération des Clés
```bash
# Alice génère sa paire de clés
python MsgToCypherPQ.py pq-keygen alice

# Bob génère sa paire de clés  
python MsgToCypherPQ.py pq-keygen bob
```

### Étape 2: Distribution Sécurisée
- Échange des clés publiques par canal sécurisé (en personne, courrier sécurisé)
- Vérification de l'intégrité des clés (empreintes)
- Conservation des clés privées en lieu sûr

### Étape 3: Communication Opérationnelle
```bash
# Alice envoie un message à Bob
python MsgToCypherPQ.py pq-enc "MAYDAY POSITION 48.8566 2.3522" bob_public.json > message.json

# Bob déchiffre le message
python MsgToCypherPQ.py pq-dec message.json bob_secret.json
```

## Recommandations de Sécurité

### Gestion des Clés
1. **Génération**: Utiliser un générateur aléatoire cryptographique sécurisé
2. **Stockage**: Clés privées sur supports chiffrés avec permissions 600
3. **Distribution**: Canal sécurisé indépendant pour les clés publiques
4. **Rotation**: Renouveler les clés selon les politiques de sécurité
5. **Destruction**: Effacement sécurisé des anciennes clés

### Opérations
1. **Vérification**: Toujours vérifier les signatures quand disponibles
2. **Intégrité**: Contrôler l'intégrité des fichiers de clés
3. **Logs**: Journaliser les opérations cryptographiques critiques
4. **Tests**: Vérifier régulièrement le fonctionnement du système

## Exemple de Workflow Complet

### Préparation (Une fois)
```bash
# Installation des dépendances
pip install -r requirements.txt

# Génération des clés pour l'équipe
python MsgToCypherPQ.py pq-keygen alice
python MsgToCypherPQ.py pq-keygen bob
python MsgToCypherPQ.py pq-keygen charlie

# Distribution sécurisée des clés publiques
```

### Mission Opérationnelle
```bash
# Alice envoie un message d'urgence
echo "SOS VESSEL SINKING 48.8566 2.3522 NEED IMMEDIATE ASSISTANCE" | \
  python MsgToCypherPQ.py pq-enc /dev/stdin bob_public.json > urgent_msg.json

# Transmission du message.json via Morse/Radio
python CWToCS8.py "$(cat urgent_msg.json)"

# Bob reçoit et déchiffre
python MsgToCypherPQ.py pq-dec urgent_msg.json bob_secret.json
```





