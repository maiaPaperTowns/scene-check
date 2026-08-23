# Deploying SceneCheck to Google Cloud

This walks through a real deployment: Vertex AI (Gemini), Firestore
(application data), Cloud Storage (uploaded screenplays), and Cloud Run
(both services). Every `PROJECT_ID` below is a placeholder -- replace it with
your own; nothing here should ever contain a real project ID or secret.

## 0. Prerequisites

- `gcloud` CLI installed and authenticated (`gcloud auth login`)
- A billing-enabled GCP project
- Docker installed locally (Cloud Build is used below, so local Docker is
  only needed if you want to build images locally instead)
- A [Parallel](https://platform.parallel.ai) API key

## 1. Project setup

```bash
export PROJECT_ID="your-project-id"
export REGION="us-central1"

gcloud config set project "$PROJECT_ID"

gcloud services enable \
  run.googleapis.com \
  aiplatform.googleapis.com \
  firestore.googleapis.com \
  storage.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com
```

## 2. Firestore

Create a native-mode Firestore database (one per project):

```bash
gcloud firestore databases create --location="$REGION" --type=firestore-native
```

## 3. Cloud Storage bucket (uploaded screenplays)

```bash
export GCS_BUCKET="${PROJECT_ID}-scenecheck-screenplays"
gcloud storage buckets create "gs://${GCS_BUCKET}" \
  --location="$REGION" \
  --uniform-bucket-level-access
```

## 4. Service account for the backend

```bash
export SA_NAME="scenecheck-backend"
export SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

gcloud iam service-accounts create "$SA_NAME" \
  --display-name="SceneCheck backend"

# Vertex AI (Gemini)
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/aiplatform.user"

# Firestore
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/datastore.user"

# Cloud Storage (uploaded screenplays)
gcloud storage buckets add-iam-policy-binding "gs://${GCS_BUCKET}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/storage.objectAdmin"
```

Cloud Run services can run *as* this service account directly (see below),
which is simpler and more secure than downloading a JSON key -- prefer that.
Only create a key if you need one for local development:

```bash
# Optional, local dev only:
gcloud iam service-accounts keys create ./gcp-key.json \
  --iam-account="$SA_EMAIL"
# Then set GOOGLE_APPLICATION_CREDENTIALS=./gcp-key.json locally, and make
# sure gcp-key.json is gitignored (it already is).
```

## 5. Store the Parallel API key in Secret Manager

```bash
echo -n "your-parallel-api-key" | gcloud secrets create parallel-api-key \
  --data-file=- --replication-policy=automatic

gcloud secrets add-iam-policy-binding parallel-api-key \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/secretmanager.secretAccessor"
```

## 6. Build and deploy the backend to Cloud Run

From the repository root (build context matters -- see `backend/Dockerfile`):

```bash
gcloud builds submit --tag "${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/backend" \
  --config=- <<'EOF'
steps:
  - name: gcr.io/cloud-builders/docker
    args: ['build', '-f', 'backend/Dockerfile', '-t', '${_IMAGE}', '.']
images: ['${_IMAGE}']
EOF
```

If that inline-config form is awkward in your shell, the equivalent two-step
version works too:

```bash
docker build -f backend/Dockerfile -t "${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/backend" .
docker push "${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/backend"
```

(Create the Artifact Registry repo first if needed:
`gcloud artifacts repositories create scenecheck --repository-format=docker --location=$REGION`.)

Deploy:

```bash
gcloud run deploy scenecheck-backend \
  --image="${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/backend" \
  --region="$REGION" \
  --service-account="$SA_EMAIL" \
  --allow-unauthenticated \
  --set-env-vars="APP_ENV=production,GOOGLE_CLOUD_PROJECT=${PROJECT_ID},GOOGLE_CLOUD_LOCATION=${REGION},GOOGLE_GENAI_USE_VERTEXAI=true,GEMINI_MODEL=gemini-3.6-flash,USE_FIRESTORE=true,GCS_BUCKET=${GCS_BUCKET},CORS_ORIGINS=https://YOUR-FRONTEND-DOMAIN" \
  --set-secrets="PARALLEL_API_KEY=parallel-api-key:latest"
```

Note the deployed URL (`gcloud run services describe scenecheck-backend --region=$REGION --format='value(status.url)'`)
-- you'll need it for the frontend build and for `CORS_ORIGINS` above.

## 7. Build and deploy the frontend to Cloud Run

`NEXT_PUBLIC_API_URL` is inlined into the JS bundle at build time, so it must
be passed as a build arg pointing at the backend URL from step 6:

```bash
export BACKEND_URL="https://scenecheck-backend-xxxxx-uc.a.run.app"

docker build \
  -f frontend/Dockerfile \
  --build-arg NEXT_PUBLIC_API_URL="$BACKEND_URL" \
  -t "${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/frontend" \
  ./frontend
docker push "${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/frontend"

gcloud run deploy scenecheck-frontend \
  --image="${REGION}-docker.pkg.dev/${PROJECT_ID}/scenecheck/frontend" \
  --region="$REGION" \
  --allow-unauthenticated
```

Then go back and update the backend's `CORS_ORIGINS` env var to the
frontend's actual Cloud Run URL:

```bash
export FRONTEND_URL="https://scenecheck-frontend-xxxxx-uc.a.run.app"
gcloud run services update scenecheck-backend \
  --region="$REGION" \
  --update-env-vars="CORS_ORIGINS=${FRONTEND_URL}"
```

## 8. Verify

```bash
curl "${BACKEND_URL}/api/health"
./scripts/smoke_test.sh "$BACKEND_URL"
```

Open `$FRONTEND_URL` in a browser, click **Try Demo Screenplay**, and confirm
the live agent progress UI runs end to end.

## Notes on alternatives

- **Frontend elsewhere (e.g. Vercel):** perfectly fine -- just set
  `NEXT_PUBLIC_API_URL` to your Cloud Run backend URL in that platform's env
  vars, and set the backend's `CORS_ORIGINS` to match. The hackathon
  requirement is that the Gemini/agent *backend* runs on Google Cloud; the
  frontend can be hosted anywhere reachable at a public URL.
- **Local service-account key vs. Cloud Run's built-in identity:** on Cloud
  Run, leave `GOOGLE_APPLICATION_CREDENTIALS` unset -- the service
  automatically authenticates as the service account you deployed with. Only
  set `GOOGLE_APPLICATION_CREDENTIALS` for local development.
