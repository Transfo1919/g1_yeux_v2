# G1 Yeux v2 : visage LED sur une seule carte

Nouvelle version du visage du robot G1 : une matrice de 1106 LED sur un seul PCB, posée devant la
tête à la place de la visière d'origine, avec la caméra du nez au centre.

La v1 (3 écrans OLED, ESP32 sur fils) reste dans le projet `g1_face_yeux`.

![Vue éclatée](cadre/option_B/B_eclate_legende.png)

## État

| Élément | État |
|---|---|
| Forme du visage (mesurée sur l'URDF Unitree) | fait |
| PCB : contour, placement des LED et des composants | fait (v0.4), DRC sans erreur |
| PCB : schéma électrique et routage | **à faire** |
| Variante éco (637 LED, ESP32 externe) | placement fait (v0.1), DRC sans erreur |
| Cadre PLA (façade + dos), option B | modélisé, **pas encore imprimé** |
| Dos de test allégé (essai sur la tête) | prêt à imprimer |
| Fixation sur la tête | **à concevoir** : il manque l'épaisseur du bord de l'ouverture et la place derrière |
| Jeu entre la tête et le dos | **à refaire** : appui plat + joint mousse, au moins 0,5 mm de jeu |
| Simulateur (PCB, acrylique fumé, LED allumées) | fait : `simulateur/index.html` |
| Firmware | **à faire** (reprendre les commandes série de la v1 : `e`, `v`, `r`, `info`) |

## Simulateur

Ouvrir `simulateur/index.html` dans un navigateur. Il affiche les 1106 LED à leur vraie place,
derrière l'acrylique fumé, dans la façade, avec l'objectif de la caméra au centre.

- Les expressions reprennent le modèle de la v1 (mêmes paramètres, mêmes noms) et se pilotent avec
  les mêmes commandes série (`e content`, `v 80`, `r 40 -20`, `info`).
- Réglages : luminosité, transmission de l'acrylique, lumière de la pièce, couleur des LED,
  diffuseur, vernis du PCB, couleur du PLA. Vues « monté », « sans acrylique » et « PCB nu ».
- Chaque LED prend une intensité de 0 à 1 selon la part de sa case couverte par le dessin. Le
  IS31FL3741 a 256 niveaux par LED, le firmware pourra faire pareil.
- Le courant affiché est un ordre de grandeur : 2 mA en moyenne par LED à fond, à confirmer avec
  la LED choisie.
- `simulateur/exporter_geo.py` régénère `geo.js` si le contour ou les LED changent.
- Images fixes : `index.html?image=content` (options `vue=nu`, `couleur=blanc`, `diff=fort`,
  `voix=0.7`...), ou `index.html?planche` pour toutes les expressions.

![Simulation, monté avec acrylique](docs/images/sim_monte_content.png)
![Simulation, PCB nu](docs/images/sim_pcb_nu_surpris.png)

## Principe

- **Face avant du PCB** : 1106 LED 0402 au pas de 2 mm, trou de 16,5 mm pour l'objectif.
- **Dos du PCB** : ESP32-S3-WROOM-1U, 4 contrôleurs IS31FL3741 (I2C, 351 LED chacun), hub USB
  FE1.1s, régulateur 3,3 V, un JST GH 5 broches vertical vers la Thor (J1) et un JST GH 4 broches
  pour la caméra (J2).
- **Un seul câble USB vers la Thor** : l'ESP32 et la caméra passent par le hub de la carte.
- **Caméra du nez** : HBVCAM OV9732 USB, carte 38 x 38 mm, montée 8 mm derrière le PCB.
  L'objectif traverse le PCB et l'acrylique.

## Variante économique (`pcb/visage_led_eco`)

Copie du projet KiCad, avec moins de LED et l'ESP32 sorti de la carte.

| | Carte complète (v0.4) | Carte éco (v0.1) |
|---|---|---|
| LED | 1106, sur toute la surface | 637, seulement autour des yeux et de la bouche |
| Contrôleurs IS31FL3741 | 4 | 2 (702 canaux, 65 de réserve) |
| ESP32-S3, hub USB, régulateur 3,3 V | sur la carte | retirés : ESP32 externe |
| Liaison | 1 câble USB vers la Thor (ESP32 + caméra) | I2C vers l'ESP32 externe (J1 : 5V, 3V3, SDA, SCL, GND) ; caméra branchée directement sur la Thor |
| Câbles vers la Thor | 1 | 2 (ESP32 et caméra) |

- **Choix des LED** : celles qu'au moins une expression allume, regard poussé à fond dans toutes
  les directions et bouche grande ouverte compris, plus une LED de marge tout autour. Les
  expressions actuelles s'affichent à l'identique (comparer dans le simulateur, réglage « Carte »).
  En revanche, on ne pourra pas dessiner hors de ces zones (texte, cœurs, animations plein visage).
- **ESP32 externe** : la carte ESP32 de la v1 convient. Câble I2C court (moins de 30 cm), à 400 kHz ;
  deux images de 351 octets par contrôleur passent à environ 50 images par seconde.
- **Consommation** : la même que la carte complète pour les expressions (mêmes LED allumées), soit
  environ 255 mA pour les LED au pire, prises sur le 5 V de la carte ESP32.
- **Économie estimée, à confirmer par un devis** : 469 LED en moins (pièces et pose, environ 3 € par
  carte), 2 IS31FL3741 en moins (environ 4 à 6 € par carte), ESP32-S3-WROOM-1U, son antenne
  externe, le hub USB, son quartz et le régulateur en moins (environ 6 à 9 € par carte), et
  3 ou 4 références « étendues » JLCPCB en moins (environ 3 € chacune par commande). Soit
  environ 13 à 18 € par carte et 10 € par commande. Pour 2 cartes : environ 35 à 45 € de moins.
  La carte ESP32 externe, elle, coûte environ 5 à 8 € si on n'a pas déjà celle de la v1.

![Carte éco, PCB nu](docs/images/sim_eco_pcb_nu.png)

## Alimentation par l'USB-C de la Thor

- **Câble** : un cordon USB-C vers USB-C (USB 2) coupé en deux. Ses 5 fils (VBUS, D-, D+, CC, GND)
  sont sertis dans un JST GH 5 broches, branché sur J1.
- **R1 (5,1 kΩ entre CC et GND)** : c'est elle qui dit au port USB-C qu'un appareil est branché.
  Sans elle, un port USB-C ne fournit pas le 5 V.
- **Lecture de CC par l'ESP32** (à câbler au schéma) : environ 0,4 V pour un port à 500 ou 900 mA,
  0,9 V à 1,5 A et 1,7 V à 3 A. Le firmware règle son budget LED en conséquence.
- **Consommation estimée** : LED environ 255 mA au pire (expressions Surpris et Parle, à 1 mA en
  moyenne par LED), caméra 120 à 200 mA, ESP32 60 à 100 mA, hub et contrôleurs environ 50 mA. Total
  environ 500 à 600 mA. Le firmware doit plafonner le courant des LED : « toutes les LED » à fond
  demanderait plusieurs ampères.
- **Thor** : sur le kit de développement, les deux USB-C sont annoncés DFP (USB 3.2 Gen 1) et
  entrée d'alimentation PD. NVIDIA ne donne pas le courant qu'ils fournissent. Le forum NVIDIA
  signale un défaut de micrologiciel PD : le port 5B (J82) ne fournit parfois pas de 5 V, et NVIDIA
  renvoie vers le distributeur pour un micrologiciel corrigé. **Vérifier le port au multimètre avant
  de brancher la carte.** Un port USB-A 3.2 marche aussi : même câble, fil CC non branché.

## Dos de test (à imprimer en premier)

`cadre/option_B/dos_test_PLA_a_plat.stl` : le dos sans l'assise qui épouse la tête. Anneau plat de
3 mm, 4 trous M2 lamés, platine et montants de la caméra conservés. Environ 10 cm³ (12,7 g en
plein) au lieu de 17 cm³. Le STL est déjà posé à plat, face du PCB sur le plateau. La platine
caméra est en porte-à-faux à 9,6 mm du plateau : il faut des supports dessous.

À vérifier sur le robot :

1. L'anneau entre dans l'ouverture de la visière sans forcer, et l'écart sur le pourtour.
2. L'écart entre l'arrière plat de l'anneau et la tête, en haut, sur les côtés et en bas (cales
   d'épaisseur ou papier plié). Ces écarts donnent l'épaisseur du joint mousse et le jeu à garder.
3. La carte caméra se visse sur la platine (M2 dans des trous de 1,7 mm) et son objectif tombe au
   centre de l'ouverture.
4. Avec la façade imprimée : les 4 vis M2 x 6 tombent dans les bossages.

`dos_test.sc` est le modèle SolidCraft, `dos_test_batch.json` les étapes de construction.

## Empilage (option B)

De l'arrière vers l'avant :

1. **Dos** (PLA) : s'appuie sur la tête, porte la caméra.
2. **PCB LED** : pincé entre le dos et la façade, aucun trou à part l'objectif.
3. **Façade** (PLA) : l'épaulement intérieur laisse 1,9 mm entre les LED et l'acrylique.
4. **Acrylique fumé** 2 mm : collé à fleur dans la façade.

Le dos et la façade sont assemblés par 4 vis M2 x 6.

## Dossiers

| Dossier | Contenu |
|---|---|
| `pcb/visage_led/` | Projet KiCad 10 et rendus |
| `pcb/visage_led/generateur/` | Scripts qui génèrent le PCB (contour, LED, composants) |
| `cadre/option_B/` | Modèle SolidCraft retenu, STL à imprimer, STEP de l'ensemble, vues |
| `cadre/option_A/` | Première idée, abandonnée : cadre glissé dans l'ouverture |
| `docs/images/` | Études de forme (place disponible, rendu de la matrice) |

## Régénérer le PCB

Avec le Python fourni par KiCad 10 :

```bash
cd pcb/visage_led
<kicad>/bin/python.exe generateur/build_pcb_B.py generateur/pcb_geo_B.json visage_led.kicad_pcb
<kicad>/bin/kicad-cli.exe pcb drc visage_led.kicad_pcb
```

Le script retrouve les bibliothèques de KiCad à partir de son Python (sinon, variable
`KICAD_FOOTPRINTS`). Il vérifie aussi que chaque composant du dos reste hors de l'anneau du dos,
des montants et du support de l'objectif.

## Repère

Toutes les cotes sont dans le plan du bord de l'ouverture du visage (incliné d'environ 6,7°) :
`u` horizontal, `v` vertical, `w` vers l'avant. Le contour de l'ouverture `C0` est dans
`pcb/visage_led/generateur/contour_ouverture_C0.json`. Les pièces s'en déduisent par décalage
(façade `C0 + 7`, PCB `C0 + 4,3`, zone des LED `C0 + 2,3`).

## Limites connues

- Les cotes viennent du modèle 3D de l'URDF Unitree. Il est fiable pour la face avant, mais
  l'intérieur de la tête y est simplifié. **Imprimer d'abord le dos seul et l'essayer sur le robot.**
- Le module ESP32 et les contrôleurs QFN n'ont pas de modèle 3D dans KiCad : ils ne sont vérifiés
  qu'en 2D, par le générateur.
