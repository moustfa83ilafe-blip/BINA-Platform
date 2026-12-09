# BINA — Scénario de vidéo de démonstration

**Durée cible :** 7 à 9 minutes  
**Langue :** français  
**Versions associées :** arabe et anglais.

## Objectif

Présenter un parcours opérationnel de gestion des installations et décrire précisément la version actuelle. La vidéo doit être enregistrée à partir de l’application réellement exécutée. L’interface intégrée est actuellement en arabe ; une narration ou des sous-titres en anglais/français peuvent l’accompagner, sans laisser entendre que les interfaces traduites sont déjà disponibles. Ne pas fabriquer d’écrans ni suggérer de déploiements chez de vrais clients.

## Préparation de l’enregistrement

- Ouvrir à l’avance la démonstration temporaire à l’adresse https://bina-demo-ui-w6ym.onrender.com ; les services Render gratuits peuvent nécessiter un délai de réveil après une période d’inactivité.
- Utiliser uniquement des données fictives. Ne saisir aucune donnée personnelle ou réelle concernant des installations.
- Trois organisations de démonstration existent dans la base actuelle. Vérifier les comptes disponibles pour chacune avant le tournage et ne présenter que les parcours réellement testés.
- Vérifier la connexion, les autorisations et l’isolation entre organisations dans un environnement de test adapté. Éviter les modifications destructives inutiles sur les données partagées de démonstration.
- La base PostgreSQL gratuite est temporaire, doit expirer le 6 janvier 2027 et ne dispose pas de sauvegardes gérées. Ne pas y stocker de fichiers importants ni prétendre qu’une procédure de sauvegarde/restauration a été testée.
- Ne jamais afficher de mots de passe, variables d’environnement, notifications personnelles ou données réelles de clients.
- Enregistrer en format paysage 1080p avec un zoom lisible.

## Séquences et narration

### Séquence 1 — Introduction (0:00–0:35)
**À l’écran :** titre BINA et page d’accueil.

**Narration :**  
« BINA est une plateforme intégrée de gestion des installations. Elle rassemble les bâtiments, les espaces, les équipements, la maintenance, les ordres de travail, les stocks et les contrats dans un espace numérique unique, afin d’aider les organisations à coordonner leurs opérations et à prendre des décisions éclairées. »

### Séquence 2 — Connexion et interface actuelle (0:35–1:10)
**À l’écran :** page de connexion et interface actuelle en arabe ; connexion avec un compte de démonstration.

**Narration :**  
« L’interface actuelle de BINA est en arabe et intègre une gestion des accès selon les rôles. Les supports de présentation en anglais et en français sont en préparation ; l’achèvement de ces deux interfaces dans l’application fait partie de la feuille de route. »

### Séquence 3 — Première organisation (1:10–2:00)
**À l’écran :** tableau de bord de Noor Facilities, liste des bâtiments, détails d’un bâtiment et espaces.

**Narration :**  
« Nous commençons par Noor Facilities. Le tableau de bord présente des indicateurs opérationnels. Nous pouvons ensuite consulter les bâtiments et les espaces de l’organisation, qui structurent les équipements et les interventions. »

### Séquence 4 — Équipements et maintenance (2:00–3:00)
**À l’écran :** fiche d’un équipement fictif et demande de maintenance associée.

**Narration :**  
« Chaque équipement possède une fiche contenant ses informations et son état. Lorsqu’une intervention est nécessaire, une demande peut être enregistrée et associée à un bâtiment ou à un équipement, avec un niveau de priorité et un statut. »

### Séquence 5 — Ordres de travail et stock (3:00–4:10)
**À l’écran :** ordre de travail, responsable et statut ; matériaux et stock.

**Narration :**  
« Les activités de maintenance sont suivies au moyen d’ordres de travail. Les matériaux utilisés peuvent être enregistrés dans le stock, afin de suivre les quantités et les coûts lorsque ces fonctions sont activées. »

### Séquence 6 — Deuxième et troisième organisations (4:10–5:30)
**À l’écran :** déconnexion ; connexion à Ofouq Services ; consultation de ses données ; répétition avec Riyada Properties.

**Narration :**  
« Chaque organisation dispose de son propre périmètre de données. Nous passons maintenant à Ofouq Services, puis à Riyada Properties. Les bâtiments, équipements et demandes affichés appartiennent à l’organisation actuellement connectée. Cette séquence ne doit être filmée qu’après validation des tests d’isolation des données. »

### Séquence 7 — Rôles, journal d’audit et exports (5:30–6:35)
**À l’écran :** utilisateurs et rôles, journal d’audit, puis rapport ou export CSV disponible.

**Narration :**  
« La plateforme comprend la gestion des utilisateurs et des rôles, un journal des opérations prises en charge, ainsi que l’export de données opérationnelles selon les autorisations. »

### Séquence 8 — Conclusion (6:35–7:15)
**À l’écran :** interface actuelle en arabe et titre BINA, avec une diapositive finale trilingue si nécessaire.

**Narration :**  
« BINA constitue une base pour une gestion plus intégrée des installations et vise à accompagner plusieurs organisations. Cette présentation est une démonstration temporaire utilisant des données fictives, et non un service permanent de production. Une exploitation institutionnelle continue nécessite encore la validation des tests d’acceptation, la revue de sécurité, un hébergement durable et des procédures de sauvegarde testées. »

## Contrôle qualité final

- [ ] Chaque écran provient d’une version réellement fonctionnelle.
- [ ] Aucune donnée personnelle, aucun mot de passe ni secret n’est visible.
- [ ] Les trois organisations ont été testées avec des comptes distincts.
- [ ] L’accès croisé aux données a été testé et refusé.
- [ ] Les noms, chiffres et dates affichés ont été vérifiés.
- [ ] L’interface filmée correspond bien à la version actuelle en arabe ; les narrations ou sous-titres en anglais/français ne laissent pas entendre que l’application est déjà traduite.
- [ ] La diapositive finale précise que les données sont fictives et qu’il s’agit d’une démonstration, non d’un hébergement de production permanent.

## Note de précision

Présenter la vidéo comme une « démonstration temporaire multi-organisations avec des données fictives », et non comme un déploiement de production dans de vraies institutions. L’interface intégrée actuelle est en arabe ; une narration ou des sous-titres anglais/français ne signifient pas que ces traductions sont achevées. Ne présenter que les fonctions vérifiées dans l’application exécutée.
