# BINA — Guide de démonstration devant le comité d’évaluation

## 1. Présentation du projet
BINA est une plateforme numérique intégrée de gestion et d’exploitation des installations. Elle regroupe les bâtiments, espaces, actifs, demandes de maintenance, ordres de travail, stocks, contrats et utilisateurs. Elle s’adresse aux propriétaires d’installations, gestionnaires de bâtiments et équipes techniques.

## 2. Problématique
Les informations relatives aux installations sont souvent réparties entre feuilles de calcul, messages et registres distincts. Il devient alors difficile de suivre l’état des actifs, de répondre aux demandes de maintenance, de contrôler les pièces de rechange et les coûts, et d’identifier les responsabilités. BINA propose un dossier opérationnel unifié et des processus connectés et traçables.

## 3. Déroulement suggéré de la démonstration (8 à 10 minutes)
Utilisez uniquement des données fictives de test. N’introduisez aucune donnée personnelle ou réelle concernant des installations devant le comité.

1. **Connexion et tableau de bord :** connectez-vous avec un compte administrateur de démonstration créé par la procédure sécurisée d’initialisation. Présentez les indicateurs des bâtiments, actifs, demandes de maintenance, ordres de travail, stocks et contrats.
2. **Bâtiments et espaces :** ouvrez le registre des bâtiments et montrez le rattachement des espaces à un bâtiment.
3. **Actifs :** ajoutez un actif fictif, par exemple un climatiseur ou une pompe, avec son code, son emplacement, son état et les informations de garantie.
4. **Maintenance :** créez une demande fictive, associez-la à un bâtiment et à un actif, puis définissez sa priorité.
5. **Ordre de travail :** montrez le suivi de la demande au moyen d’un ordre de travail, avec un responsable, un statut et une planification.
6. **Stocks et matériaux :** présentez un article fictif et enregistrez son utilisation dans un ordre de travail. Expliquez que le système vérifie la quantité disponible et met à jour le stock et le coût dans une même opération.
7. **Contrats et utilisateurs :** présentez les contrats ainsi que la gestion des comptes et des rôles.
8. **Traçabilité et rapports :** terminez par le journal d’audit, les notifications, les pièces jointes et l’export CSV.

Ne présentez que les étapes testées dans l’environnement de démonstration réel. Si aucune base de données ni aucun compte de démonstration n’est prêt, utilisez des captures d’écran ou un enregistrement vidéo ; ne prétendez pas qu’un système fonctionne en direct.

## 4. Éléments différenciateurs
- Processus connecté, de l’installation et de l’actif jusqu’à la demande, l’ordre de travail, les matériaux et les coûts.
- Architecture multi-organisations avec séparation des données au niveau applicatif et base de données.
- Accès selon les rôles, authentification et historique des opérations.
- Pièces jointes privées, notifications et exportation des données.
- Architecture évolutive fondée sur une application web, une API et une base relationnelle.

## 5. Technologies
- **Frontend :** React, TypeScript et Vite ; interface actuelle en arabe avec mise en page RTL.
- **Backend :** Python et FastAPI.
- **Base de données :** PostgreSQL avec migrations Alembic.
- **Sécurité :** authentification JWT, hachage des mots de passe, contrôle des autorisations et séparation par organisation.
- **Exploitation :** Docker Compose, Nginx et configuration HTTPS Caddy pour le déploiement de production.

## 6. Modèle économique
BINA peut être proposée sous forme d’abonnement SaaS, avec des offres selon le nombre de bâtiments, d’actifs, d’utilisateurs et de modules. Des services complémentaires pourront inclure le paramétrage, la migration des données, la formation, le support technique et l’intégration de systèmes de capteurs et de maintenance.

## 7. Réalisé et éléments prévus
**Présent dans le dépôt :** application web en arabe, API, migrations de base de données, authentification, gestion des utilisateurs, modules opérationnels, tests automatisés et configuration des conteneurs et du déploiement.

**Avant une exploitation commerciale publique :** déployer sur un VPS, associer un nom de domaine, configurer les secrets de production, réaliser les tests d’acceptation, l’audit de sécurité et un exercice de restauration des sauvegardes. L’interface entièrement multilingue, les intégrations IoT, la facturation et la messagerie ne sont pas présentées comme des fonctions déjà livrées.

## 8. Questions possibles du comité
**BINA est-elle uniquement un système de maintenance ?** Non. La maintenance fait partie d’un processus plus large couvrant les bâtiments, espaces, actifs, stocks, contrats et ressources opérationnelles.

**Comment les données des organisations sont-elles protégées ?** La conception prévoit plusieurs organisations, l’authentification, les autorisations par rôle et la limitation des accès aux données de chaque organisation. Un audit indépendant reste nécessaire avant la mise en production.

**La plateforme utilise-t-elle déjà des appareils IoT ?** L’architecture peut être étendue pour connecter des capteurs et des systèmes de bâtiments. Ne présentez pas cette intégration comme réalisée sans appareil connecté et test documenté.

**La plateforme est-elle déjà accessible publiquement sur Internet ?** Oui. Une démonstration publique temporaire est disponible à l’adresse https://bina-demo-ui-w6ym.onrender.com, avec l’API à https://bina-demo-api-w6ym.onrender.com. Il ne s’agit pas d’une version commerciale de production ; les services gratuits peuvent s’endormir en période d’inactivité et la base gratuite doit expirer le 6 janvier 2027 sans sauvegardes gérées. Il faut retester la connexion et chaque fonction prévue avant la présentation au comité et n’utiliser que des données fictives.

**Quelles sont les prochaines étapes ?** Achever les interfaces anglaise et française, développer les analyses, ajouter les intégrations IoT, améliorer les processus des équipes de terrain et mener un projet pilote avec un organisme bénéficiaire.

## 9. Liens du projet
- Dépôt : https://github.com/moustfa83ilafe-blip/BINA-Platform
- Pull request : https://github.com/moustfa83ilafe-blip/BINA-Platform/pull/1
- Actions : https://github.com/moustfa83ilafe-blip/BINA-Platform/actions