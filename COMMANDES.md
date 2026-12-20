# Commandes du TP (à exécuter depuis le dossier tp-conteneurs)

## Partie 1 - Vérification
docker --version
docker compose version
kubectl version --client
kind version
docker info
docker run --rm hello-world

## Partie 2 - Construction des images
docker build -t tp-api:v1 ./backend
docker build -t tp-frontend:v1 ./frontend
docker images

## Partie 3 - Docker Compose
docker compose up -d --build
docker compose ps
docker compose logs --tail=30
# Navigateur : http://localhost:8080
docker network ls
docker network inspect tp-conteneurs_backend_net
docker compose exec db pg_isready -U tpuser -d produits
# Persistance
docker compose down
docker compose up -d
# (ne PAS utiliser "down -v" sinon les données sont perdues)

## Partie 4 - Kubernetes
kind create cluster --name tp-k8s
kind get clusters
kubectl get nodes
kubectl get pods -n kube-system
kind load docker-image tp-api:v1 --name tp-k8s
kind load docker-image tp-frontend:v1 --name tp-k8s
kubectl create namespace tp
kubectl config set-context --current --namespace=tp

kubectl apply -f k8s/01-database.yaml
kubectl get pods
kubectl get services
kubectl get pvc
kubectl rollout status deployment/db

kubectl apply -f k8s/02-api.yaml
kubectl rollout status deployment/api
kubectl get pods -o wide
kubectl get services

kubectl apply -f k8s/03-frontend.yaml
kubectl get all

## Partie 5 - Exploration, exposition, scaling, résilience
kubectl get deployments
kubectl get pods -o wide
kubectl get services
kubectl describe deployment api
kubectl logs deployment/api

# Exposition (laisser ce terminal ouvert) -> http://localhost:8081
kubectl port-forward service/frontend 8081:80

# Scaling
kubectl get pods -l app=api
kubectl scale deployment api --replicas=3
kubectl get pods -l app=api -o wide
kubectl get deployment api
kubectl get endpointslice -l kubernetes.io/service-name=api

# Résilience
kubectl get pods -l app=api
kubectl delete pod NOM_DU_POD
kubectl get pods -l app=api -w

# Rolling update : ajouter la route /version à la fin de backend/app.py
#
#   @app.route("/version")
#   def version():
#       return jsonify(version="v2")
#
docker build -t tp-api:v2 ./backend
kind load docker-image tp-api:v2 --name tp-k8s
kubectl set image deployment/api api=tp-api:v2
kubectl rollout status deployment/api
kubectl get pods -l app=api -w

# Test (2 terminaux)
kubectl port-forward service/api 5000:5000
curl http://localhost:5000/version        # {"version":"v2"}

# Rollback
kubectl rollout undo deployment/api
kubectl rollout status deployment/api
kubectl get deployment api -o wide
kubectl rollout history deployment/api

## Nettoyage
docker compose down
kind delete cluster --name tp-k8s
