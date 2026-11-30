# Miroir IA : l'IA apprend TON visage, puis te reconnaît en direct sur la webcam.
# Lancement : python demarrer.py
# Étape 1 : elle prend 300 photos de toi (bouge doucement la tête).
# Étape 2 : la webcam s'ouvre et écrit ton prénom en vert, ou « inconnu » en rouge.
# Touche q pour fermer chaque fenêtre.

import subprocess
import sys
from pathlib import Path

dossier = Path(__file__).parent
fichier_prenom = dossier / "prenom.txt"
if not fichier_prenom.exists():
    fichier_prenom.write_text(input("Ton prénom : ").strip() or "Moi", encoding="utf-8")

photos = list((dossier / "mes_visages").glob("moi_*.png"))
if len(photos) < 100:
    input("Étape 1 : seul devant la caméra, bouge doucement la tête. Appuie sur Entrée pour commencer...")
    subprocess.run([sys.executable, str(dossier / "capture.py"), "300"], check=True)

print("Étape 2 : reconnaissance en direct (touche q pour arrêter)")
subprocess.run([sys.executable, str(dossier / "webcam.py"), "1.3"], check=True)
