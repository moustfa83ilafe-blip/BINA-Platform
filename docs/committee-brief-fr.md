# BINA — Note de présentation du projet

**Nom :** BINA  
**Catégorie :** Plateforme intégrée de gestion et d’exploitation des bâtiments et installations, proposée en mode SaaS.

## Concept
BINA réunit dans une seule plateforme les bâtiments, espaces, actifs, demandes de maintenance, ordres de travail, stocks, contrats et utilisateurs, au lieu de dépendre de fichiers, de messages et de registres dispersés.

## Besoin et solution
Les propriétaires et exploitants d’installations ont besoin d’une vision unifiée de leurs bâtiments et équipements, ainsi que d’un suivi traçable de la maintenance, des équipes, des matériaux et des coûts. BINA propose une base opérationnelle interconnectée, des processus structurés, des tableaux de bord, des accès selon les rôles et un journal d’audit.

## Modules principaux
1. Gestion des organisations, utilisateurs et rôles.
2. Gestion des bâtiments et des espaces.
3. Registre des actifs, état et informations de garantie.
4. Demandes de maintenance, ordres de travail et affectations.
5. Stocks et matériaux utilisés, liés aux coûts des ordres de travail.
6. Contrats, pièces jointes et notifications.
7. Tableaux de bord, historique d’audit et exportation des données.

## Valeur ajoutée
- Meilleure visibilité sur l’exploitation des installations.
- Suivi de la maintenance, de la demande à la réalisation.
- Réduction de la dispersion de l’information et clarification des responsabilités.
- Liaison entre les matériaux consommés, les ordres de travail et les coûts.
- Architecture multi-organisations adaptée à une offre par abonnement.

## Architecture technique
Interface React/TypeScript, services FastAPI, base PostgreSQL, authentification JWT, migrations Alembic, tests CI et conteneurs Docker. L’interface utilisateur actuelle est en arabe avec une mise en page de droite à gauche.

## État d’avancement
Le dépôt contient une application fonctionnelle, des modules opérationnels et des tests automatisés. Une exécution antérieure de GitHub Actions a réussi les contrôles backend, frontend et conteneurs ; une exécution ultérieure déclenchée par des modifications documentaires a été annulée et ne doit pas être présentée comme réussie. Une démonstration publique temporaire est actuellement hébergée sur Render : interface https://bina-demo-ui-w6ym.onrender.com et disponibilité de l’API https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready. Il s’agit d’un environnement de test et de démonstration, et non d’une version commerciale de production. Sa base PostgreSQL gratuite doit expirer le 6 janvier 2027 et ne dispose pas de sauvegardes gérées. Le lancement en production nécessite un hébergement durable, un nom de domaine, une configuration sécurisée, des tests d’acceptation et un audit de sécurité indépendant.

## Feuille de route
- Achever les interfaces utilisateur en anglais et en français.
- Réaliser un projet pilote avec un organisme bénéficiaire et améliorer les processus.
- Ajouter, en option, des intégrations avec les systèmes des bâtiments et les capteurs IoT.
- Développer l’analyse avancée et les alertes intelligentes.
- Proposer des abonnements, du support technique, de la formation et des intégrations d’entreprise.

**Vision :** Passer d’un suivi fragmenté et réactif à une exploitation unifiée, mesurable et fondée sur les données.