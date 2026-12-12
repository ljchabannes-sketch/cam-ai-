# Cam AI — l'IA qui apprend à te reconnaître

Une petite IA qui apprend **ton** visage avec ta webcam, puis te reconnaît en direct :
ton prénom en **vert** si c'est toi, « inconnu » en **rouge** pour tout autre visage.

## Version web (Chromebook, rien à installer)

Ouvre **https://ljchabannes-sketch.github.io/cam-ai-/** dans Chrome, écris un prénom,
coche la case d'accord, clique sur « Apprendre ce visage », et c'est parti.
Tu peux ajouter plusieurs personnes (chacune devant la caméra, et d'accord) :
l'IA les reconnaît toutes en même temps. Tout reste dans ton navigateur.

## Lancer (version Python)

1. Installe [Python](https://www.python.org/downloads/). Sur Windows, coche « Add Python to PATH ».
2. Télécharge ce dépôt (bouton vert **Code → Download ZIP**) et dézippe-le.
3. Double-clique sur `lancer_windows.bat` (Windows) ou lance `./lancer_mac_linux.sh` (Mac/Linux).
4. Tape ton prénom.
5. Reste seul devant la webcam et bouge doucement la tête : elle prend 300 photos de toi.
6. La webcam s'ouvre et te reconnaît. Touche `q` pour fermer.

## Comment ça marche

- `capture.py` détecte ton visage (OpenCV) et l'enregistre en 64×64 pixels gris.
- `webcam.py` résume chaque visage en 60 nombres (PCA), puis mesure la distance avec tes photos.
  Trop loin de toi = « inconnu ». Le jeu public Olivetti (40 volontaires) l'aide à apprendre
  à quoi ressemble un visage en général.
- `demarrer.py` enchaîne les deux.

## Règles

- Seulement ton propre visage. Ne l'utilise pas sur d'autres gens sans leur accord.
- Elle ne connaît qu'une personne (toi) et ne cherche jamais qui est quelqu'un d'autre.
- Tout reste sur ton ordinateur, dans `mes_visages/`. Rien n'est envoyé sur Internet
  (sauf le téléchargement du jeu Olivetti au premier lancement).
- Pour tout effacer : supprime `mes_visages/` et `prenom.txt`.
