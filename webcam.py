# Webcam, étape 2 : l'IA te reconnaît en direct, ou répond « inconnu ».
# Lancement : .venv/bin/python webcam.py 1.3    (touche q pour arrêter)
# Le nombre à la fin règle la tolérance : plus il est grand, plus l'IA te reconnaît
# facilement, mais plus elle risque aussi d'accepter quelqu'un d'autre.
#
# Elle ne connaît qu'UNE personne : toi (tes photos de capture.py, sur ton ordinateur).
# Tout le reste est « inconnu ». Elle ne cherche jamais qui est quelqu'un d'autre.

import sys
from pathlib import Path

import cv2
import numpy as np
from sklearn.datasets import fetch_olivetti_faces
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

# On réutilise les deux fonctions écrites dans capture.py (pas besoin de les recopier)
from capture import preparer, trouver_visage

dossier = Path(__file__).parent
# Ton prénom, enregistré par demarrer.py dans prenom.txt
fichier_prenom = dossier / "prenom.txt"
PRENOM = fichier_prenom.read_text(encoding="utf-8").strip() if fichier_prenom.exists() else "Moi"


def apprendre(dossier_photos, tolerance=1.1):
    # 1. Charger tes photos, dans l'ordre où elles ont été prises
    fichiers = sorted(Path(dossier_photos).glob("moi_*.png"))
    if len(fichiers) < 20:
        raise SystemExit("Pas assez de photos : lance d'abord capture.py")
    mes_photos = np.array([cv2.imread(str(f), cv2.IMREAD_GRAYSCALE) for f in fichiers])

    # 2. Charger d'autres visages, pour apprendre à quoi ressemble un visage
    # Olivetti est en nombres de 0 à 1 ; tes photos en 0 à 255. On convertit pour qu'ils soient pareils,
    # et equalizeHist leur donne le même traitement de lumière que tes photos.
    olivetti = fetch_olivetti_faces(data_home=dossier / "donnees_visages").images
    autres = np.array([cv2.equalizeHist((p * 255).astype(np.uint8)) for p in olivetti])

    # 3. Garder 1 photo sur 5 de côté pour régler le seuil
    # % 5 == 0 : les photos numéro 0, 5, 10, 15... (le % donne le reste de la division)
    reglage = np.arange(len(mes_photos)) % 5 == 0
    train = mes_photos[~reglage].reshape(-1, 4096) / 255  # aplatit chaque photo en 4096 nombres de 0 à 1
    pca = PCA(n_components=60, whiten=True, random_state=0)
    # La PCA apprend sur tes photos ET sur Olivetti : elle apprend ce qui distingue des visages en général
    pca.fit(np.concatenate([train, autres.reshape(-1, 4096) / 255]))
    # ... mais la mémoire ne contient QUE tes empreintes
    memoire = NearestNeighbors(n_neighbors=1).fit(pca.transform(train))

    # Une fonction dans une fonction : elle « se souvient » de pca et memoire
    def distance(photos):
        # Distance entre chaque photo et ta photo la plus ressemblante
        return memoire.kneighbors(pca.transform(photos.reshape(-1, 4096) / 255))[0].ravel()

    # 4. Seuil : un peu au-dessus des distances de tes propres photos
    # percentile 95 : 95 % de tes photos de réglage sont plus proches que ça
    seuil = np.percentile(distance(mes_photos[reglage]), 95) * tolerance
    # Vérification : quelle part des 400 visages Olivetti serait bien rejetée ?
    rejetes = (distance(autres) > seuil).mean()
    print(f"Seuil : {seuil:.2f}")
    print(f"Visages Olivetti répondus « inconnu » : {rejetes:.1%}")
    return distance, seuil


if __name__ == "__main__":
    tolerance = float(sys.argv[1]) if len(sys.argv) > 1 else 1.1
    distance, seuil = apprendre(dossier / "mes_visages", tolerance)
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Webcam introuvable : vérifie qu'aucune autre application ne l'utilise.")

    while True:  # boucle infinie : on s'arrête avec « break » (touche q ou webcam coupée)
        ok, image = camera.read()
        if not ok:
            break
        gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        visage = trouver_visage(gris)
        if visage is not None:
            x, y, l, h = visage
            d = distance(preparer(gris, visage))[0]
            reconnu = d <= seuil
            texte = f"{PRENOM if reconnu else 'inconnu'} ({d:.1f})"
            couleur = (0, 255, 0) if reconnu else (0, 0, 255)  # vert ou rouge (en Bleu, Vert, Rouge)
            cv2.rectangle(image, (x, y), (x + l, y + h), couleur, 2)
            cv2.putText(image, texte, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, couleur, 2)
        cv2.imshow("Webcam (q pour arreter)", image)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
