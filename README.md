# Conteneurisation et orchestration d'une application 3-tiers avec Docker et Kubernetes
![Description de l'image](architecture.png)

## 1. Présentation du projet

Ce laboratoire pratique a pour objectif de découvrir la conteneurisation et l'orchestration d'applications à travers le déploiement d'une application web 3-tiers.

L'application est composée de trois couches :

- **Frontend :** interface web développée en HTML, JavaScript et servie par NGINX.
- **Backend :** API REST développée avec Python et Flask, exécutée avec Gunicorn.
- **Base de données :** PostgreSQL pour le stockage des données.

Le projet utilise deux technologies principales :

- **Docker Compose :** pour construire, exécuter et gérer plusieurs conteneurs sur une même machine.
- **Kubernetes :** pour orchestrer les conteneurs, gérer les déploiements, le réseau, le stockage persistant et la résilience de l'application.

## 2. Objectifs pédagogiques

À travers ce TP, les objectifs sont de :

- Comprendre le fonctionnement de Docker et des images de conteneurs.
- Construire des images Docker pour le frontend et le backend.
- Déployer une application multi-conteneurs avec Docker Compose.
- Comprendre les réseaux Docker et la communication entre services.
- Utiliser les volumes pour assurer la persistance des données.
- Découvrir l'architecture et les composants de Kubernetes.
- Déployer une application avec des Deployments, Services et PVC.
- Comprendre le fonctionnement des Pods, ReplicaSets et Namespaces.
- Tester le scaling, la résilience et les mises à jour progressives (Rolling Updates).

## 3. Architecture de l'application

L'application suit une architecture 3-tiers :

```text
                 UTILISATEUR
                      |
                      v
             +------------------+
             |     FRONTEND     |
             |   HTML / JS      |
             |      NGINX       |
             +------------------+
                      |
                      v
             +------------------+
             |    BACKEND API   |
             |   Python Flask   |
             |     Gunicorn     |
             +------------------+
                      |
                      v
             +------------------+
             |    DATABASE      |
             |    PostgreSQL    |
             +------------------+
```

### Communication entre les composants

| Composant | Port | Rôle |
|---|---:|---|
| Frontend | 80 | Interface web |
| API | 5000 | Traitement des requêtes |
| PostgreSQL | 5432 | Stockage des données |

## 4. Technologies et outils utilisés

| Technologie | Utilisation |
|---|---|
| Docker | Construction et exécution des conteneurs |
| Docker Compose | Orchestration locale des services |
| Kubernetes | Orchestration des conteneurs |
| kind | Création d'un cluster Kubernetes local |
| kubectl | Administration du cluster Kubernetes |
| Python / Flask | Développement de l'API |
| Gunicorn | Serveur d'application Python |
| NGINX | Serveur web du frontend |
| PostgreSQL | Système de gestion de base de données |
| PowerShell | Exécution des commandes sous Windows |

## 5. Structure du projet

```text
containers-tp/
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── index.html
│   └── Dockerfile
│
├── k8s/
│   ├── 01-database.yaml
│   ├── 02-api.yaml
│   └── 03-frontend.yaml
│
├── compose.yaml
├── README.md
└── COMMANDES.md
```

## 6. Partie 1 — Construction des images Docker

Les images Docker du backend et du frontend sont construites séparément.

### Construction de l'image API

```powershell
docker build -t tp-api:v1 ./backend
```

### Construction de l'image Frontend

```powershell
docker build -t tp-frontend:v1 ./frontend
```

### Vérification des images

```powershell
docker images
```

Ces commandes permettent de créer les images qui seront utilisées ensuite par Docker Compose et Kubernetes.

## 7. Partie 2 — Déploiement avec Docker Compose

Docker Compose permet de lancer les trois services avec une seule configuration.

### Démarrage des services

```powershell
docker compose up -d
```

### Vérification des conteneurs

```powershell
docker compose ps
```

### Vérification de la connexion PostgreSQL

```powershell
docker compose exec db pg_isready -U tpuser -d produits
```

### Exploration des réseaux Docker

```powershell
docker network inspect containers-tp_backend_net
docker network inspect containers-tp_frontend_net
```

L'application utilise deux réseaux :

- `frontend_net` : permet la communication entre le frontend et l'API.
- `backend_net` : permet la communication entre l'API et PostgreSQL.

L'API est connectée aux deux réseaux, tandis que le frontend et la base de données ne sont pas directement connectés entre eux.

### Persistance des données

Un volume Docker nommé `postgres_data` est utilisé pour conserver les données PostgreSQL indépendamment du cycle de vie du conteneur.

Pour arrêter et supprimer les conteneurs :

```powershell
docker compose down
```

Le volume nommé est conservé, ce qui permet de retrouver les données lors du prochain démarrage.

Attention : `docker compose down -v` supprime également les volumes déclarés par le projet.

## 8. Partie 3 — Vérification de la persistance

Cette étape permet de comprendre la différence entre un conteneur et un volume Docker.

La commande :

```powershell
docker volume ls
```

permet de vérifier que le volume `containers-tp_postgres_data` existe toujours après l'arrêt des conteneurs.

**Conclusion :** les conteneurs peuvent être supprimés et recréés sans nécessairement perdre les données PostgreSQL, car celles-ci sont stockées dans un volume indépendant.

## 9. Partie 4 — Déploiement avec Kubernetes

### 9.1. Création du cluster Kubernetes

Un cluster local est créé avec kind :

```powershell
kind create cluster --name tp-k8s
```

Vérification :

```powershell
kind get clusters
kubectl get nodes
```

### 9.2. Vérification des composants système

```powershell
kubectl get pods -n kube-system
```

Cette commande permet de vérifier les composants internes du cluster, notamment CoreDNS, etcd, kube-apiserver et kube-scheduler.

### 9.3. Chargement des images Docker dans kind

Les images locales doivent être transférées dans le nœud du cluster :

```powershell
kind load docker-image tp-api:v1 --name tp-k8s
kind load docker-image tp-frontend:v1 --name tp-k8s
```

Cette opération permet à Kubernetes d'utiliser les images locales sans avoir besoin de les télécharger depuis un registre distant.

### 9.4. Création du namespace

```powershell
kubectl create namespace tp
kubectl config set-context --current --namespace=tp
```

Le namespace `tp` permet de regrouper les ressources Kubernetes de notre application.

### 9.5. Déploiement de PostgreSQL

```powershell
kubectl apply -f k8s/01-database.yaml
```

Ce fichier définit les ressources nécessaires à la base de données :

- Secret : informations sensibles de connexion.
- PersistentVolumeClaim (PVC) : demande de stockage persistant.
- Deployment : gestion du Pod PostgreSQL.
- Service : accès réseau stable à PostgreSQL.

Vérification du déploiement :

```powershell
kubectl get pods
kubectl get services
kubectl get pvc
kubectl rollout status deployment/db
```

### 9.6. Déploiement du backend API

```powershell
kubectl apply -f k8s/02-api.yaml
kubectl rollout status deployment/api
```

Vérification :

```powershell
kubectl get pods -o wide
kubectl get services
```

Le Service `api` permet aux autres composants de communiquer avec le backend via une adresse stable.

### 9.7. Déploiement du frontend

```powershell
kubectl apply -f k8s/03-frontend.yaml
```

Vérification globale :

```powershell
kubectl get all
```

À ce stade, les trois composants sont déployés dans Kubernetes :

- PostgreSQL : Running.
- API : Running.
- Frontend : Running.

Les Services sont de type `ClusterIP`, ce qui signifie qu'ils sont accessibles depuis l'intérieur du cluster.

## 10. Partie 5 — Exploration, exposition et résilience de Kubernetes

Cette partie consiste à approfondir l'administration du cluster et à tester les fonctionnalités principales de Kubernetes.

### 10.1. Exploration des ressources

Afficher les Deployments :

```powershell
kubectl get deployments
```

Afficher les Pods :

```powershell
kubectl get pods -o wide
```

Afficher les Services :

```powershell
kubectl get services
```

Examiner la configuration du Deployment API :

```powershell
kubectl describe deployment api
```

Consulter les logs de l'API :

```powershell
kubectl logs deployment/api
```

**Objectif :** comprendre l'état des ressources, examiner les configurations et consulter les journaux d'exécution.

### 10.2. Exposition du frontend avec Port Forwarding

```powershell
kubectl port-forward service/frontend 8081:80
```

Cette commande établit un transfert de port entre la machine locale et le Service Kubernetes.

Ouvrir ensuite dans le navigateur :

```text
http://localhost:8081
```

Le terminal doit rester ouvert pendant l'utilisation du port forwarding.

**Objectif :** accéder à l'application depuis le navigateur sans exposer directement le Service sur le réseau externe.

### 10.3. Scaling horizontal de l'API

Afficher les Pods de l'API :

```powershell
kubectl get pods -l app=api
```

Augmenter le nombre de réplicas à trois :

```powershell
kubectl scale deployment api --replicas=3
```

Vérifier les nouveaux Pods :

```powershell
kubectl get pods -l app=api -o wide
```

Vérifier le Deployment :

```powershell
kubectl get deployment api
```

Examiner les EndpointSlices :

```powershell
kubectl get endpointslice -l kubernetes.io/service-name=api
```

**Objectif :** comprendre le scaling horizontal et observer comment Kubernetes crée plusieurs instances de l'API pour répondre aux besoins de l'application.

### 10.4. Test de résilience : suppression d'un Pod

Afficher les Pods de l'API :

```powershell
kubectl get pods -l app=api
```

Supprimer un Pod en remplaçant `NOM_DU_POD` par son nom réel :

```powershell
kubectl delete pod NOM_DU_POD
```

Observer la recréation automatique :

```powershell
kubectl get pods -l app=api -w
```

**Objectif :** vérifier que Kubernetes maintient le nombre de réplicas souhaité. Lorsqu'un Pod est supprimé, le ReplicaSet crée automatiquement un nouveau Pod pour le remplacer.

### 10.5. Mise à jour de l'API (Rolling Update)

Ajouter à la fin de `backend/app.py` une nouvelle route :

```python
@app.route("/version")
def version():
    return jsonify(version="v2")
```

Construire la nouvelle image :

```powershell
docker build -t tp-api:v2 ./backend
```

Charger l'image dans le cluster :

```powershell
kind load docker-image tp-api:v2 --name tp-k8s
```

Mettre à jour l'image utilisée par le Deployment :

```powershell
kubectl set image deployment/api api=tp-api:v2
```

Suivre la mise à jour :

```powershell
kubectl rollout status deployment/api
kubectl get pods -l app=api -w
```

**Objectif :** comprendre le mécanisme de Rolling Update, qui permet de remplacer progressivement les anciennes instances par les nouvelles.

### 10.6. Tester la nouvelle version

Dans un premier terminal :

```powershell
kubectl port-forward service/api 5000:5000
```

Dans un deuxième terminal :

```powershell
curl.exe http://localhost:5000/version
```

Résultat attendu :

```json
{"version":"v2"}
```

Ce test permet de vérifier que la nouvelle version de l'API est bien déployée.

### 10.7. Rollback : retour à la version précédente

Pour annuler la dernière mise à jour :

```powershell
kubectl rollout undo deployment/api
```

Vérifier le résultat :

```powershell
kubectl rollout status deployment/api
kubectl get deployment api -o wide
kubectl rollout history deployment/api
```

**Objectif :** découvrir le mécanisme de rollback qui permet de revenir à une version précédente en cas de problème après un déploiement.

## 11. Nettoyage de l'environnement

Après avoir terminé toutes les expériences et sauvegardé les captures d'écran nécessaires :

### Arrêter Docker Compose

```powershell
docker compose down
```

### Supprimer le cluster Kubernetes

```powershell
kind delete cluster --name tp-k8s
```

Attention : ne pas utiliser `docker compose down -v` si l'on souhaite conserver les données PostgreSQL.

## 12. Conclusion

Ce laboratoire permet de comprendre les principes fondamentaux de la conteneurisation et de l'orchestration des applications.

La première partie avec Docker Compose montre comment construire et exécuter plusieurs conteneurs, organiser leur communication avec des réseaux virtuels et assurer la persistance des données avec des volumes.

La deuxième partie avec Kubernetes approfondit la gestion des applications conteneurisées à travers les Pods, Deployments, Services, Namespaces et PersistentVolumeClaims.

Enfin, les manipulations de la cinquième partie permettent d'étudier des fonctionnalités essentielles d'un environnement orchestré : exposition des services, scaling horizontal, résilience des Pods, mises à jour progressives et retour à une version précédente.

**Ce TP met ainsi en évidence le passage d'une simple exécution de conteneurs à une orchestration automatisée et résiliente d'une application distribuée.**