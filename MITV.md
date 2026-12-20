# Lumen pour la Mi TV 4

Copie de `lumen-i18n`, branche `logo-fixes` (la version installée sur la Shield), adaptée à la Xiaomi Mi TV 4 (MOSR4).

## La TV
- Google TV 11, écran 1280×720 à 213 dpi (960×540 dp, comme la Shield : la mise en page ne change pas).
- 1,4 Go de mémoire, 32 bits, `ro.config.low_ram=true`.
- ADB : `adb connect 192.168.1.101:5555`.
- Lanceur actuel : CleanYourTV (`com.gathin.tvhome`), avec ses services d'accessibilité `InputKeyService` et `HomeKeyService`.

## Adaptations faites (non compilées pour l'instant)
1. Les fonds intégrés sont en 1280×720 (3,5 Mo de mémoire par image affichée au lieu de 8). Les photos nature de la version Shield ont ensuite été remplacées par les fonds néon (voir plus bas).
2. Tes propres photos sont décodées à la taille réelle de l'écran au lieu de 1080p (`loadBackground`).
3. Sur un appareil à mémoire réduite, un seul fond retravaillé est gardé en cache au lieu de quatre (`graded`, drapeau `lowRam`).
4. Le bouton Home renvoie aussi vers Lumen quand l'accueil Xiaomi PatchWall (`com.mitv.tvhome.atv`) passe au premier plan (`HomeButtonService`).
5. Version affichée : `2.3-mitv`.

Les fonctions Google TV sont détectées à l'exécution. Exception : la pilule « Home » (panneau Google Home) est masquée dans cette version, car le panneau existe sur la Mi TV mais Google refuse de l'ouvrir (« Un problème est survenu. Réessayez plus tard. », vérification d'éligibilité du compte échouée).

## Thème K-pop / Séoul néon (demandé pour la fille de l'utilisateur)
- Interrupteur `NEON_THEME` et palette (`ACCENT` rose néon, `ACCENT_SOFT` violet…) en haut de `MainActivity`.
- 6 fonds originaux dessinés par `tools/make-neon-backgrounds.py` (aucune photo, aucun vrai groupe ni logo) : Séoul la nuit (fond par défaut, fichier `forest.jpg`), pont sur le Han, ruelle aux néons, concert et lightsticks, cerisiers la nuit, « 사랑해 ». Aperçu : `docs/fonds-kpop.jpg`.
- Les fonds ne sont plus re-colorés selon l'heure et la météo (le néon resterait terne) ; la météo reste en animation.
- Pétales de cerisier toute l'année, jour et nuit, à la place des lucioles, oiseaux et poussières.
- Salutation en hangeul sous « Bonjour/Bonsoir », avec sa prononciation (`res/values/korean.xml`, non traduite exprès).
- Pastilles, cadre de sélection et panneau de réglages en rose/violet, horloge avec un halo rose.
- Maquette simulée (pas une capture) : `docs/apercu-theme-kpop.jpg`.

## Économiseur d'écran « Diaporama Séoul » (`KpopDream`)
- Diaporama : 20 s par image, zoom lent et fondu, heure en rose néon + « 안녕하세요 » en bas à droite, crédit de la photo en bas à gauche. Images décodées à la taille de l'écran, deux en mémoire au plus.
- Images : les 6 fonds néon + 11 photos libres (4 CC0, 2 CC BY-SA, 5 Unsplash). Liste et crédits : `res/values/screensaver.xml` ; sources et licences : `docs/CREDITS-photos.md` ; planche : `docs/photos-economiseur.jpg`.
- À choisir sur la TV : Paramètres → Économiseur d'écran → « Diaporama Séoul ».

## Installé sur la TV (2026-12-20)
- Lumen est l'accueil (`cmd package set-home-activity`), son service Home est le seul service d'accessibilité actif, WRITE_SECURE_SETTINGS accordé. Bouton Home testé (touche simulée par ADB).
- Économiseur : `com.home.tvlauncher/.KpopDream`, testé (fondu, crédits, ~85 Mo avec Lumen ouvert).
- État d'avant : `docs/etat-tv-avant-lumen.txt`. Pour revenir à CleanYourTV :
  `adb shell cmd package set-home-activity com.gathin.tvhome/.MainActivity`
  `adb shell settings put secure enabled_accessibility_services com.gathin.tvhome/.InputKeyService:com.gathin.tvhome/.HomeKeyService`
  `adb shell settings put secure screensaver_components com.google.android.apps.tv.dreamx/.service.Backdrop`

## Reste à faire
- Compiler (outils installés le 2026-12-20) :
  `ANDROID_SDK=/usr/lib/android-sdk KEYSTORE=$HOME/Android/lumen-mitv.keystore ./build-linux.sh`
- Installer sur la TV : `adb -s 192.168.1.101:5555 install -r build/lumen.apk`
- Tester la mémoire en vrai (`dumpsys meminfo com.home.tvlauncher`) ; si la TV rame encore, réduire les pétales ou couper les effets météo par défaut.
