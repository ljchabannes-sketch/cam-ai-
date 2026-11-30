# Webcam, étape 1 : prendre des photos de TON visage, en rafale.
# Lancement : .venv/bin/python capture.py 1000    (touche q pour arrêter)
# Le nombre à la fin est le nombre de photos à ajouter (100 par défaut).
# Les photos restent sur ton ordinateur, dans le dossier mes_visages.
#
# Règle : seulement ton propre visage, en local. On n'utilise jamais ça sur d'autres gens.

import sys   # sys.argv : les mots écrits après le nom du programme dans le terminal
import time  # pour mesurer le temps entre deux photos
from pathlib import Path

import cv2  # OpenCV : la bibliothèque de vision par ordinateur (webcam, images, détection)

dossier = Path(__file__).parent
# Un détecteur de visages tout prêt, livré avec OpenCV (méthode « Haar », très ancienne et rapide).
# Il dit OÙ il y a un visage dans l'image, pas À QUI il appartient.
detecteur = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def trouver_visage(image_grise):
    # Renvoie le plus grand visage de l'image, ou None
    # 1.2 : le détecteur essaie plusieurs tailles, chaque fois 20 % plus grand.
    # 6 : il faut 6 détections qui se recouvrent pour y croire (moins de fausses alertes).
    # minSize=(100, 100) : on ignore les visages trop petits (loin de la caméra).
    trouves = detecteur.detectMultiScale(image_grise, 1.2, 6, minSize=(100, 100))
    if len(trouves) == 0:
        return None
    # Chaque visage trouvé = (x, y, largeur, hauteur). On garde celui qui a la plus grande surface.
    return max(trouves, key=lambda v: v[2] * v[3])


def preparer(image_grise, visage):
    # Découpe le visage et le met au même format que les photos Olivetti
    x, y, l, h = visage
    # image_grise[y:y + h, x:x + l] découpe le rectangle du visage (lignes d'abord, puis colonnes).
    # resize : 64×64 pixels. equalizeHist : étale les gris pour que la lumière de la pièce compte moins.
    return cv2.equalizeHist(cv2.resize(image_grise[y:y + h, x:x + l], (64, 64)))


# Ce bloc ne s'exécute que si on lance CE fichier directement.
# Si un autre programme fait « import capture » (comme webcam.py), il peut utiliser
# trouver_visage et preparer sans lancer la webcam.
if __name__ == "__main__":
    dossier_photos = dossier / "mes_visages"
    dossier_photos.mkdir(exist_ok=True)  # crée le dossier s'il n'existe pas encore
    camera = cv2.VideoCapture(0)  # 0 = la première webcam de l'ordinateur
    if not camera.isOpened():
        raise SystemExit("Webcam introuvable : vérifie qu'aucune autre application ne l'utilise.")

    print("Bouge doucement la tête, change d'expression. Tu dois être seul devant la caméra.")
    compte = 0
    # On continue la numérotation pour ajouter des photos sans écraser les anciennes
    deja_la = len(list(dossier_photos.glob("moi_*.png")))
    derniere_photo = 0
    objectif = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    while compte < objectif:
        ok, image = camera.read()  # lit une image de la webcam
        if not ok:
            break
        gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  # OpenCV range les couleurs en Bleu-Vert-Rouge
        visage = trouver_visage(gris)
        if visage is not None:
            x, y, l, h = visage
            cv2.rectangle(image, (x, y), (x + l, y + h), (0, 255, 0), 2)  # cadre vert autour du visage
            if time.time() - derniere_photo > 0.05:  # au plus une photo toutes les 0,05 s
                compte += 1
                # f"{...:04}" écrit le numéro sur 4 chiffres : moi_0001.png, moi_0002.png...
                cv2.imwrite(str(dossier_photos / f"moi_{deja_la + compte:04}.png"), preparer(gris, visage))
                derniere_photo = time.time()
        cv2.putText(image, f"{compte}/{objectif}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Capture (q pour arreter)", image)
        # waitKey(1) attend 1 ms une touche ; & 0xFF garde le code de la touche
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()  # libère la webcam pour les autres applications
    cv2.destroyAllWindows()
    print(f"{compte} photos ajoutées, {deja_la + compte} au total dans mes_visages")
