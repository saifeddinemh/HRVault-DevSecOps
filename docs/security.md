# HRVault — dossier de sécurité (préparation)
## Périmètre
Données fictives uniquement. Application locale, employés, RH, administrateur. Aucun test sur un tiers.
## Modèle STRIDE
| Menace | Actif | Mesure |
|---|---|---|
| Spoofing | Session | Hachage des mots de passe, clé aléatoire, cookies |
| Tampering | Congés | CSRF, contrôle serveur des rôles |
| Repudiation | Actions | Événements structurés et ID de corrélation |
| Information disclosure | Salaires | Autorisation par objet |
| Denial of service | API | Limites CPU/mémoire ; limitation de débit à ajouter |
| Elevation of privilege | Administration | RBAC applicatif et Kubernetes |
## Quatre failles à documenter dans une branche de laboratoire isolée
| Faiblesse initiale à reproduire | Correctif présent dans app.py | Vérification |
|---|---|---|
| IDOR sur dossier salarié | Contrôle propriétaire/rôle | alice reçoit 403 sur dossier bob |
| Accès RH sans rôle | privileged() | alice reçoit 403 sur liste employés |
| Injection SQL dans recherche | Paramètres psycopg | tests de recherche et SAST |
| XSS dans demandes de congés | Échappement Jinja + CSP | texte HTML rendu échappé |
Ne pas publier une branche vulnérable sur un serveur accessible. Les preuves avant/après restent à réaliser. Cartographier avec OWASP Top 10 édition demandée par l'enseignant.
## Politique de blocage
SAST ERROR, secrets détectés, dépendances/images/IaC HIGH ou CRITICAL bloquent la livraison. Ces seuils limitent les risques élevés ; analyser les autres résultats manuellement. Toute exception doit avoir justification, responsable et date d'expiration (aucune par défaut).
## Incident
Rejouer un accès interdit à un dossier depuis le compte de test alice. Collecter le JSON access_denied avec correlation_id via docker compose logs web ou kubectl logs. Détecter, contenir (révoquer la session/clé si compromise), éradiquer (corriger autorisation), rétablir (redéployer et retester), apprendre (ajouter test et revue). Un tableau de bord et une alerte automatique restent à intégrer.
## Secrets
Générer uniquement des valeurs de test. Pour la démonstration de fuite, utiliser un dépôt local jetable et une valeur fictive, révoquer/faire tourner la valeur avant de purger l'historique, puis rescanner. Ne jamais committer les vrais secrets.
## Limites
Le pipeline, les images et le cluster n'ont pas été exécutés dans l'environnement de génération. Les résultats et captures devront être obtenus pendant la réalisation. Le test HTTP authentifié est une régression ciblée, pas un scan ZAP complet. TLS, stockage persistant, utilisateurs DB à privilèges distincts et télémétrie centralisée restent à compléter.
