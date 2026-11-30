# HRVault — DevSecOps
Prototype de gestion RH : dossiers salariés, salaires fictifs, demandes de congés, rôles employé/RH/admin.

## Démarrage local (Linux, WSL ou Git Bash avec Docker Compose)
```sh
umask 077
printf 'DB_PASSWORD=%s\nSESSION_KEY=%s\nDEMO_PASSWORD=%s\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" "$(openssl rand -hex 24)" > .env
docker compose up -d --build
```
Ouvrir http://localhost:8080/login. Comptes : alice, bob, rh, admin. Mot de passe de laboratoire : valeur DEMO_PASSWORD dans .env (commun uniquement pour ce prototype).
```sh
set -a; source .env; set +a
python tests/security.py
docker compose logs web
```
## Kubernetes (cluster local avec CNI appliquant NetworkPolicy)
Construire `docker build -t hrvault:local .` puis charger l'image dans le cluster (kind load docker-image hrvault:local ou minikube image load hrvault:local).
```sh
set -a; source .env; set +a
kubectl create namespace hrvault
kubectl label namespace hrvault pod-security.kubernetes.io/enforce=restricted --overwrite
kubectl -n hrvault create secret generic db-secrets --from-literal=POSTGRES_USER=hrvault --from-literal=POSTGRES_DB=hrvault --from-literal=POSTGRES_PASSWORD="$DB_PASSWORD"
kubectl -n hrvault create secret generic web-secrets --from-literal=DATABASE_URL="postgresql://hrvault:$DB_PASSWORD@db/hrvault" --from-literal=SESSION_KEY="$SESSION_KEY" --from-literal=DEMO_PASSWORD="$DEMO_PASSWORD" --from-literal=COOKIE_SECURE=0
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/network.yaml
kubectl -n hrvault rollout status deployment/web
kubectl -n hrvault port-forward svc/web 8080:8080
```
Le pod PostgreSQL utilise un volume éphémère pour le laboratoire. Le serveur web peut redémarrer pendant l'initialisation de la DB. Pod Security Admission applique le profil restricted. Vérifier le rejet d'une charge non conforme et les flux réseau. Le port-forward est réservé à la démonstration locale ; ne pas exposer le prototype sur Internet.
## CI/CD
Pousser le dépôt sur GitHub : workflow Security gate (SAST, SCA, secrets, IaC, image), puis test HTTP authentifié après démarrage Compose. Les outils et images externes sont à valider et épingler par digest avant livraison définitive.
## Travail restant pour la soutenance
- Faire valider le thème par l'enseignant.
- Construire et tester la version initiale imparfaite dans un environnement isolé ; conserver les preuves avant/après sans secrets.
- Exécuter le pipeline, vérifier le blocage et la rotation/purge d'un secret fictif.
- Exécuter un scan ZAP authentifié après déploiement et intégrer ses preuves au pipeline.
- Tester le cluster, la segmentation, le refus d'admission et les droits ; intégrer métriques et alerte.
- Finaliser le rapport, les captures et les fiches individuelles selon les contributions réelles.
Voir docs/security.md. Les tests de syntaxe Python ont été exécutés, pas les tests d'intégration. Assistance IA utilisée pour la génération du prototype ; validation humaine requise.
