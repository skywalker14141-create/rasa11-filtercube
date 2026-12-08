# Changeur motorisé à quatre filtres pour RASA 11 V2

Prototype indépendant inspiré du principe de bascule latérale du Wanderer FilterCube. Il est dimensionné pour un Celestron RASA 11 V2, une ZWO ASI6200MM Pro et quatre filtres ronds Astronomik de 50 mm. Un filtre entre dans le faisceau à la fois. L'enveloppe maximale visée pour l'ensemble monté est de **114 mm**.

## Version actuelle · V7 FreeCAD

- [Kit complet V7 à télécharger](V7/RASA11-V7-Kit-rond.zip)
- [Assemblage FreeCAD](V7/RASA11-V7-Assemble.FCStd) et [vue d’un secteur](V7/RASA11-V7-Un-secteur.FCStd)
- [Notice de montage](V7/RASA11-V7-Notice-atelier.pdf), [fichiers STEP](V7/STEP/) et [STL pour le banc](V7/STL-banc/)

Décompresser le kit, puis lancer `Lancer-V7.cmd` sous Windows. Le lanceur utilise `D:\FreeCAD_26.3\bin\freecad.exe`. Avec une autre installation, ouvrir l’assemblage dans FreeCAD et exécuter `Choisir-un-filtre.FCMacro`. Le sélecteur permet de choisir un filtre, de déplacer son volet et de masquer la coque pour inspecter la transmission.

La V7 reçoit quatre **filtres ronds Ø50 mm**, avec deux vis M2 de retenue côté télescope. Chaque servo KST X06H est fixé sur un **support monobloc nervuré**, vissé au socle et à la couronne. Une came actionne les poussoirs de fin de course. Les deux demi-coques opaques délimitent un diamètre extérieur de **113,6 mm**.

Le montage et 100 positions de 0 à 99° ont été vérifiés en CAO. Le sélecteur simule le mécanisme dans FreeCAD. L’ouverture mécanique de Ø49,2 mm produit du vignettage dans les coins du plein format à f/2,2 selon le modèle géométrique. Les interfaces réelles, la rigidité sous effort et l’illumination par filtre restent à vérifier sur l’instrument.

## Prototype historique · V2 OpenSCAD

![Vue CAO du banc ouvert](assemblage.png)

### Documentation et fichiers

- [Plan initial et étude optique](Plan-RASA11-V2-changeur-4-filtres.pdf)
- [Plan révisé avec assemblage, motorisation, câblage et réglage caméra](Plan-RASA11-V2-motorisation-et-reglage-camera.pdf)
- [Assemblage OpenSCAD](Changeur-RASA11-V2.scad)
- [Pièces de banc en STL dans le kit](Changeur-RASA11-V2-kit-de-banc.zip)
- [Kit de banc ZIP](Changeur-RASA11-V2-kit-de-banc.zip)

Le plan révisé de la V2 abaisse le mécanisme de 1,8 mm et reprend les dégagements de la bride caméra. Le plan initial conserve les principes optiques, les références et la spécification de commande N.I.N.A.

### Première impression

1. Conserver les cinq fichiers SCAD dans le même dossier. Ouvrir `Changeur-RASA11-V2.scad` et choisir `secteur` pour voir un moteur complet ou `ensemble` pour voir les quatre.
2. Imprimer le socle, la couronne et le cadre arrière. Ajouter un support servo, un support Hall, une came, un bouchon, un levier, une biellette et un volet plein. Les STL sont en millimètres.
3. Monter un axe acier Ø2,5 mm et les articulations selon le plan révisé. Vérifier la course 0–102° à la main avec un filtre factice avant de brancher le servo.
4. Régler les deux butées mécaniques, puis les capteurs. Vérifier que le volet reste dans chacun de ses sièges quand le servo est coupé. Répliquer ensuite l'ensemble pour les quatre volets.

### Motorisation et fins de course

Chaque volet emploie un servo Hitec HS-65MG, deux butées M2, deux capteurs Hall TI DRV5033 et un poussoir d'indexage. Les butées règlent l'angle. Les capteurs confirment la position. La logique doit ranger le filtre actif, attendre que les quatre volets soient confirmés rangés, puis engager le suivant. Une erreur de position doit couper le mouvement et invalider l'index.

Pour N.I.N.A., le plan décrit une passerelle ASCOM Alpaca FilterWheel et son protocole USB. La position vaut −1 pendant le mouvement et 0–3 seulement après confirmation. Le micrologiciel, la passerelle et le test de blocage des poses en cas de défaut restent à réaliser sur le banc.

### Caméra et optique

Le tirage nominal du RASA est de 72,8 mm jusqu'au capteur. Le montage direct ASI6200MM Pro, avec la platine ZWO de 5 mm déposée, laisse 60,3 mm entre le plan d'appui RASA et la caméra nue. Quatre cales métalliques appairées règlent le tirage par leur épaisseur moyenne et le tilt par leur différence. Relever les perçages et le relief de la caméra avant d'usiner la bride.

Mesurer le diamètre extérieur, l'épaisseur et l'ouverture libre de chaque filtre. À f/2,2, le montage peut ajouter du vignettage dans les coins du plein format. Vérifier les références Astronomik, mesurer les flats par filtre et contrôler les reflets des filtres rangés.

### Vérifications et limites

Les 14 STL ont été exportés et contrôlés comme volumes fermés. Une interférence came–support a été corrigée en CAO et ce dégagement a été vérifié à cinq angles. Le capot est coté à Ø113,5 mm. Le passage au calibre de Ø114 mm doit être contrôlé sur l'ensemble physique avec câblage et visserie. Le premier montage se fait avec des masses factices. Pour porter la caméra, réaliser les pièces structurelles en métal et conserver une retenue mécanique indépendante.

Les références de composants et les sources constructeur sont réunies dans les PDF. Présentation du mécanisme commercial à [2 min 23 s](https://www.youtube.com/watch?v=4Q_bfku5vH4&t=143s).
