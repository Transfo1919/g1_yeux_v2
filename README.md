# G1 Yeux v2 : visage LED sur une seule carte

Nouvelle version du visage du robot G1 : une matrice de 1106 LED sur un seul PCB, posée devant la
tête à la place de la visière d'origine, avec la caméra du nez au centre.

La v1 (3 écrans OLED, ESP32 sur fils) reste dans le projet `g1_face_yeux`.

![Vue éclatée](cadre/option_B/B_eclate_legende.png)

## État

| Élément | État |
|---|---|
| Forme du visage (mesurée sur l'URDF Unitree) | fait |
| PCB : contour, placement des LED et des composants | fait (v0.3), DRC sans erreur |
| PCB : schéma électrique et routage | **à faire** |
| Cadre PLA (façade + dos), option B | modélisé, **pas encore imprimé** |
| Fixation sur la tête | **à concevoir** : il manque l'épaisseur du bord de l'ouverture et la place derrière |
| Jeu entre la tête et le dos | **à refaire** : appui plat + joint mousse, au moins 0,5 mm de jeu |
| Firmware | **à faire** (reprendre les commandes série de la v1 : `e`, `v`, `r`, `info`) |

## Principe

- **Face avant du PCB** : 1106 LED 0402 au pas de 2 mm, trou de 16,5 mm pour l'objectif.
- **Dos du PCB** : ESP32-S3-WROOM-1U, 4 contrôleurs IS31FL3741 (I2C, 351 LED chacun), hub USB
  FE1.1s, régulateur 3,3 V, deux JST GH 4 broches verticaux (USB vers la Thor, caméra).
- **Un seul câble USB vers la Thor** : l'ESP32 et la caméra passent par le hub de la carte.
- **Caméra du nez** : HBVCAM OV9732 USB, carte 38 x 38 mm, montée 8 mm derrière le PCB.
  L'objectif traverse le PCB et l'acrylique.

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
