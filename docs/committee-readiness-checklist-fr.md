# BINA — Liste de vérification pour le comité et la mise en production

Cette liste distingue la préparation de la démonstration devant le comité de l'autorisation d'une véritable mise en production. Cochez un point uniquement après avoir effectué et vérifié le test.

## 1. Préparation de la démonstration
- [ ] Ouvrir la démonstration temporaire Render à l’adresse https://bina-demo-ui-w6ym.onrender.com et vérifier qu’elle est prête avant la présentation. Effectuer les tests de création/modification/suppression dans un environnement de test isolé, et non sur les données partagées de démonstration.
- [ ] Créer un compte administrateur de démonstration via la procédure sécurisée d'initialisation ; ne jamais partager son mot de passe.
- [ ] Vérifier que le tableau de bord s'affiche sans erreur.
- [ ] Présenter un bâtiment, un espace et un actif fictifs.
- [ ] Créer une demande de maintenance fictive liée au bâtiment/à l'actif.
- [ ] Créer un ordre de travail, l'affecter et modifier son statut.
- [ ] Enregistrer l'utilisation d'un matériau fictif et vérifier la mise à jour du stock et du coût.
- [ ] Présenter les contrats, utilisateurs et rôles.
- [ ] Présenter les notifications, le journal d'audit, les pièces jointes et l'export CSV.
- [ ] Préparer un enregistrement d'écran de secours en cas de panne de la démonstration ou du réseau.
- [ ] Utiliser uniquement des données fictives ; ne pas afficher de données personnelles ou réelles d'installations.

## 2. Vérification technique avant livraison
- [ ] Les tests backend réussissent avec PostgreSQL.
- [ ] La compilation et les tests frontend réussissent.
- [ ] La configuration Docker Compose et les tests de démarrage des conteneurs réussissent.
- [ ] Examiner l'audit des dépendances npm et corriger les alertes élevées/critiques.
- [ ] Tester chaque rôle, y compris les tentatives d'accès aux données d'une autre organisation.
- [ ] Tester le téléversement/téléchargement des pièces jointes, les limites de taille et les types autorisés.
- [ ] Tester la déduction du stock et la modification/suppression des matériaux avec rapprochement des coûts.
- [ ] Effectuer un véritable exercice de sauvegarde et de restauration dans un environnement isolé.
- [ ] Vérifier les secrets, CORS, HTTPS et le pare-feu.

## 3. Conditions de mise en production publique
- [ ] Choisir et sécuriser un VPS Linux.
- [ ] Enregistrer un nom de domaine et configurer DNS et HTTPS.
- [ ] Définir des secrets de production uniques en dehors du dépôt Git.
- [ ] Effectuer un audit de sécurité indépendant et des tests d'acceptation utilisateur.
- [ ] Définir les politiques de confidentialité, conservation des données, assistance et mises à jour.
- [ ] Documenter la réponse aux incidents et les procédures de reprise du service.

## État de la démonstration et périmètre actuel
Une démonstration publique temporaire est disponible sur Render à l’adresse https://bina-demo-ui-w6ym.onrender.com, avec la disponibilité de l’API à https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready. Il ne s’agit pas d’un hébergement de production permanent. Les services Render gratuits peuvent s’endormir en période d’inactivité ; la base PostgreSQL gratuite doit expirer le 6 janvier 2027 et ne dispose pas de sauvegardes gérées. Utiliser uniquement des données fictives et ne pas téléverser de fichiers importants.

L’interface intégrée actuelle est en arabe. Ne présentez pas les interfaces anglaise et française comme achevées tant qu’elles ne sont pas implémentées et testées dans l’application. Une narration ou des sous-titres en anglais/français peuvent accompagner l’interface arabe, sans laisser entendre que l’interface est traduite. L’IoT, la facturation et la messagerie externe restent des évolutions futures sauf si des intégrations fonctionnelles ont été implémentées et testées.

Juste avant la présentation, ouvrez le lien de démonstration, laissez le service se réveiller s’il était inactif, puis testez la connexion et chaque parcours prévu. Préparez un enregistrement d’écran vérifié comme solution de secours.

**Règle de livraison :** la présence du code dans le dépôt ne suffit pas ; chaque test doit être exécuté et son résultat consigné.