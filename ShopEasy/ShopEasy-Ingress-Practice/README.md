# ShopEasy – Kubernetes Ingress Practice

A beginner-friendly, three-service e-commerce demo for practising Docker, Kubernetes Services, and GKE Ingress.

## Architecture

- `/` → frontend-service
- `/products` → products-service
- `/cart` → cart-service

Each service is a separate Flask application, Deployment, and ClusterIP Service. GKE Ingress provides one external HTTP entry point and routes requests to the correct Service.

## Prerequisites

- Google Cloud project with billing enabled
- An existing GKE cluster (Autopilot or Standard) in a supported configuration
- `gcloud`, `kubectl`, and Docker installed
- Permission to push images to Artifact Registry and create/use GKE load-balancing resources

> Cost note: GKE workloads, Artifact Registry storage, external IPs, and load balancers may incur charges. Use an existing cluster if possible and delete the practice namespace when finished. Deleting the Ingress may take several minutes to clean up cloud load-balancer resources.

## 1. Configure your project and cluster

Set your project and cluster details:

```bash
gcloud config set project YOUR_PROJECT_ID

# For a regional cluster:
gcloud container clusters get-credentials YOUR_CLUSTER_NAME \
  --region YOUR_REGION

# For a zonal cluster, use --zone YOUR_ZONE instead.
kubectl get nodes
```

If using an existing cluster, do not create another one just for this exercise.

## 2. Create an Artifact Registry Docker repository

Choose a region close to your GKE cluster:

```bash
export PROJECT_ID="$(gcloud config get-value project)"
export REGION="asia-south1"
export REPOSITORY="shopeasy"

gcloud services enable artifactregistry.googleapis.com

gcloud artifacts repositories create "$REPOSITORY" \
  --repository-format=docker \
  --location="$REGION" \
  --description="ShopEasy ingress practice images"
```

If the repository already exists, you can skip the create command.

Configure Docker authentication:

```bash
gcloud auth configure-docker "${REGION}-docker.pkg.dev"
```

## 3. Build and push the three images

Run these commands from the project root directory:

```bash
export PROJECT_ID="$(gcloud config get-value project)"
export REGION="asia-south1"
export REPOSITORY="shopeasy"

docker build -t "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/frontend:v1" ./frontend
docker build -t "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/products:v1" ./products
docker build -t "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/cart:v1" ./cart

docker push "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/frontend:v1"
docker push "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/products:v1"
docker push "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/cart:v1"
```

## 4. Update image names in Kubernetes manifests

Open these files:

- `k8s/frontend.yaml`
- `k8s/products.yaml`
- `k8s/cart.yaml`

Replace `PROJECT_ID` and `REGION` in each image reference with your actual values. Example:

```yaml
image: asia-south1-docker.pkg.dev/my-gcp-project/shopeasy/frontend:v1
```

The GKE node/workload identity must be able to pull from Artifact Registry. For a cluster in the same project, the default setup often already has access; otherwise grant the appropriate Artifact Registry Reader permission to the identity used by the cluster.

## 5. Deploy the applications

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/frontend.yaml
kubectl apply -f k8s/products.yaml
kubectl apply -f k8s/cart.yaml

kubectl rollout status deployment/frontend -n shopeasy
kubectl rollout status deployment/products -n shopeasy
kubectl rollout status deployment/cart -n shopeasy

kubectl get pods,svc -n shopeasy
```

All three Deployments should become ready before you create the Ingress.

## 6. Create the GKE Ingress

```bash
kubectl apply -f k8s/ingress.yaml
kubectl get ingress -n shopeasy -w
```

GKE provisions an external Application Load Balancer. Provisioning can take several minutes. When the `ADDRESS` field appears, test:

```bash
curl "http://EXTERNAL_IP/"
curl "http://EXTERNAL_IP/products"
curl "http://EXTERNAL_IP/cart"
```

Or open those URLs in a browser.

Expected service identifiers in the response:
- `frontend`
- `products`
- `cart`

The Ingress uses longest-path matching: `/products` and `/cart` take precedence over `/`.

## 7. Understand and inspect

```bash
kubectl describe ingress shopeasy-ingress -n shopeasy
kubectl get ingress shopeasy-ingress -n shopeasy -o yaml
kubectl get pods,svc,endpoints -n shopeasy
kubectl get events -n shopeasy --sort-by=.lastTimestamp
kubectl logs deployment/frontend -n shopeasy
```

In Google Cloud Console, inspect **Network Services → Load balancing** to see the load balancer, URL map, backend services, and health checks created for the Ingress.

### Troubleshooting

- **Ingress address is pending:** wait a few minutes, then inspect `kubectl describe ingress`.
- **404:** check the URL path and Ingress rules.
- **502/503 or unhealthy backend:** confirm Pods are Ready, Services select the correct labels, Service port is `80`, targetPort is `8080`, and `/health` responds successfully.
- **ImagePullBackOff:** check the image URL, Artifact Registry repository, and image-pull permissions.
- **Application returns 404 for nested paths:** this demo defines only `/`, `/health`, `/products`, and `/cart` as routed entry paths. The Ingress forwards the original path; it does not strip prefixes automatically.

## 8. Clean up

Delete the practice namespace. This removes the Deployments, Services, and Ingress resource:

```bash
kubectl delete namespace shopeasy
```

GKE load-balancer cleanup is asynchronous. Check **Network Services → Load balancing** after a while to confirm the associated resources have been removed. Delete the Artifact Registry repository too if you no longer need the images:

```bash
gcloud artifacts repositories delete shopeasy \
  --location=asia-south1
```

Only delete the repository if it was created solely for this exercise and you no longer need its images.

## Learning exercises

1. Change the frontend replica count from 2 to 3 and observe the Pods.
2. Add a `/offers` route to the products app and route `/offers` to `products-service`.
3. Break a Service selector intentionally in a disposable test, observe the failure, then fix it.
4. Inspect the GKE URL map and backend health.
5. Add host-based routing using a domain you control.
6. After learning Ingress, explore GKE Gateway API for new cloud-native routing projects.

## Important GKE note

This project uses the GKE-managed external Ingress controller through the `kubernetes.io/ingress.class: "gce"` annotation. It does not install the community NGINX Ingress Controller. GKE Ingress and NGINX Ingress are different implementations.
