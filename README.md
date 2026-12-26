# Jellyfin Theme - Glassmorphism

A sleek and modern **theme for Jellyfin** inspired by the **glassmorphism design trend**. Customize your Jellyfin experience with this visually appealing and user-friendly theme.

This theme is a fork of the original design shared on Reddit: [My custom CSS for Movies/TV show sections](https://www.reddit.com/r/jellyfin/comments/12wpxry/my_custom_css_for_moviestv_show_sections/).

---

## 🎨 Features

- **Glassmorphism Design**: Adds a frosted glass aesthetic to your Jellyfin interface.
- **Responsive and Lightweight**: Designed to work seamlessly across devices.
- **Easy Installation**: Integrates directly into your Jellyfin custom CSS.

---

## 🖼️ Preview

### Elegant Glassmorphism in Action:

![Glassmorphism Screenshot 1](https://github.com/alexyle/jellyfin-theme/blob/main/assets/293199066-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Glassmorphism Screenshot 2](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298104937-fdf4ad37-5cd5-4f94-985f-196143d8daf8.png?raw=true)

![Glassmorphism Screenshot 3](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298105470-024a3f5f-f19d-4ad2-825c-23353e630223.png?raw=true)

![Glassmorphism Screenshot 4](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199066-a7b851a6-303f-4489-a7bc-6362a92e0d0a.png?raw=true)

---

## Feature

### Custom Music Player

![Glassmorphism Screenshot 5](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298192076-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Glassmorphism Screenshot 6](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

### Liquid glass

![Glassmorphism Screenshot 7](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-323f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Glassmorphism Screenshot 8](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-423f-8412-a7bc-6362a92e0d0a.png?raw=true)

### Backdrop support

![Glassmorphism Screenshot 9](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199066-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

---


## 📥 Installation Guide

Follow these simple steps to apply the Glassmorphism theme to your Jellyfin instance:

1. Open your Jellyfin dashboard.
2. Navigate to `Dashboard > Branding > Custom CSS`.
3. Paste the following CSS import link:

   ```css
   @import 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/theme.css';
    ```

   with liquid glass (only works on Chromium-based browsers)

   ```css
   @import 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@liquid-glass/glassmorphism/theme.css';
   ```

## 🧪 Environnement de démonstration

Le dossier [`demo/`](demo/) contient un Jellyfin isolé et un générateur de médias de démo entièrement fictifs. Il crée 8 films, 3 séries avec 9 épisodes, 5 albums avec 25 pistes audio, des affiches originales et des fichiers NFO en français. Les médias restent dans `demo/media/` et la configuration secondaire dans `demo/config/` (ignorés par Git).

Prérequis : Docker, Python 3 et FFmpeg. `start.sh` détecte l’accès Docker direct ou via sudo.

```bash
cd demo
./start.sh
```

Ouvre ensuite <http://localhost:8096>, termine l'assistant initial avec un compte administrateur local, puis lance :

```bash
./configure.sh
```

Le script ajoute les bibliothèques `Films`, `Séries` et `Musique`, puis place un import vers `glassmorphism/theme.css` dans `Dashboard > Branding > Custom CSS`. Le port 8096 est limité à la machine locale.

Jellyfin 12 demande au moins 2 Go libres pour ses dossiers de données et de cache. Le script place ces deux dossiers dans `/dev/shm` afin de tenir sur de petites partitions. Les médias restent dans `demo/media/`, mais les réglages Jellyfin sont temporaires et sont perdus au redémarrage de la machine.

Pour arrêter le serveur : `sudo docker stop jellyfin-theme-demo`. Pour supprimer les données locales : `sudo docker rm jellyfin-theme-demo`, puis `rm -rf config cache media` depuis ce dossier.

Le script `python3 generate_media.py` reconstruit tout le catalogue local. Les titres, synopsis, pistes et pochettes sont fictifs. Aucune œuvre commerciale n’est téléchargée.

## Vérifications navigateur avec GitHub Actions

Le workflow `.github/workflows/test-theme.yml` démarre un Jellyfin temporaire, génère ce catalogue et vérifie le thème avec Chromium, Firefox et WebKit aux formats 390×844, 768×1024, 1366×768 et 1920×1080. Il s’exécute sur les pull requests vers `main`, les pushs sur `main` et peut être lancé depuis l’onglet Actions. Les captures et le rapport Playwright sont conservés 14 jours.

Pour lancer la même suite localement avec Node.js, npm, Docker et FFmpeg installés :

```bash
npm install
npx playwright install chromium firefox webkit
python demo/generate_media.py
docker run -d --name jellyfin-ci -p 127.0.0.1:8096:8096 -v "$PWD/demo/media:/media:ro" jellyfin/jellyfin:10.10.7
npm run test:e2e
```

Les tests configurent le compte `theme-ci` et les bibliothèques de test au premier démarrage. Les captures et traces Playwright se trouvent dans `test-results/`.
   
