# Lab pedagogique — Bruteforce ethique (Northwind OS)

Portail de login volontairement vulnerable, avec un vrai design et
un panneau de supervision en direct, pour enseigner le bruteforce
puis sa correction, dans un cadre 100% autorise.

## Contenu du dossier

```
app.py              -> version VULNERABLE (partie 1 du cours)
app_secure.py        -> version CORRIGEE avec rate-limiting (partie 2)
templates/           -> login.html, success.html
static/style.css     -> design du portail
wordlist.txt          -> liste de mots de passe a donner a l'eleve
bruteforce.py          -> script pret a l'emploi pour l'eleve
STUDENT_GUIDE.md       -> guide a transmettre tel quel a l'eleve
requirements.txt
```

## Regles du cadre ethique (a poser avant de commencer)

1. Cette app tourne sur un serveur que TU controles. Pose un cadre
   ecrit avec ton eleve : ces techniques ne doivent jamais etre
   utilisees contre un systeme sans autorisation explicite
   (art. 323-1 du Code penal : acces frauduleux a un systeme = delit).
2. Heberge idealement sur un reseau local / VM isolee plutot qu'expose
   sur Internet.
3. Change `app.secret_key` si tu exposes ca plus largement qu'un cours.

## Partie 1 — Installation et lancement (sur TON serveur)

```bash
cd bruteforce-lab
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

L'app tourne sur `http://<ip-de-ton-serveur>:5000`. Donne cette IP,
le fichier `wordlist.txt`, `bruteforce.py` et `STUDENT_GUIDE.md` a ton
eleve : il a toutes les commandes pretes a copier-coller dedans.

Pendant qu'il attaque, surveille en direct sur
`http://<ip-de-ton-serveur>:5000/admin/attempts`.

## Partie 2 — La defense

Une fois que l'eleve a trouve le mot de passe avec `app.py`, coupe le
serveur (Ctrl+C) et relance avec la version corrigee :

```bash
pip install -r requirements.txt   # installe Flask-Limiter au passage
python3 app_secure.py
```

`app_secure.py` ajoute deux protections :
- limite de 5 requetes par minute par IP (Flask-Limiter),
- verrouillage d'un compte apres 5 echecs consecutifs.

Demande a l'eleve de relancer `bruteforce.py` (ou Hydra) contre cette
version : il devrait se faire bloquer tres vite, ce qui illustre
concretement pourquoi ces protections existent. C'est le vrai
debrief pedagogique de l'exercice.

## Pour aller plus loin (mention en debrief)

En production reelle, on ajoute en plus : authentification a deux
facteurs (MFA), captcha apres N echecs, fail2ban au niveau du serveur
(bannissement d'IP), et des politiques de mot de passe fort.

## Déploiement sur Render (gratuit)

### 1. Pousser le code sur GitHub

```bash
cd bruteforce-lab
git init
git add .
git commit -m "lab bruteforce pedagogique"
```

Crée un repo (public ou privé, peu importe) sur github.com, puis :

```bash
git remote add origin https://github.com/<ton-pseudo>/bruteforce-lab.git
git branch -M main
git push -u origin main
```

### 2. Créer le service sur Render

1. Va sur https://render.com, crée un compte (gratuit, via GitHub
   c'est le plus rapide).
2. Dashboard → "New +" → "Web Service".
3. Connecte ton repo GitHub `bruteforce-lab`.
4. Render détecte le `Procfile` automatiquement. Vérifie/règle :
   - **Environment** : Python 3
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `gunicorn app:app --workers 1` (déjà dans le Procfile)
   - **Instance Type** : Free
5. Clique "Create Web Service". Le premier déploiement prend 2-3 min.

### 3. Récupérer l'URL

Render te donne une URL du style :
```
https://bruteforce-lab-xxxx.onrender.com
```

C'est cette URL que tu donnes à ton élève, à mettre dans
`bruteforce.py` (remplace `TARGET_URL`) et dans `STUDENT_GUIDE.md`.

### À savoir avec le tier gratuit

- L'app s'endort après 15 min sans trafic. Le premier appel après une
  pause prend ~30s à réveiller le service — previens ton élève si la
  première requête semble bloquée.
- Pas de Security Group à gérer comme sur AWS : l'URL est publique par
  défaut. Pour ce lab ponctuel ce n'est pas grave (pas de données
  sensibles, juste un exercice), mais évite de la laisser tourner
  indéfiniment après le cours : va dans Render → ton service →
  "Settings" → "Suspend" ou supprime le service une fois terminé.
- Pour passer à `app_secure.py` (partie défense), change juste le
  Start Command sur Render en `gunicorn app_secure:app --workers 1`
  et redéploie (ou crée un 2e service Render dédié).
