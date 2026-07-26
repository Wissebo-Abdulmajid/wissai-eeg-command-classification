#!/usr/bin/env bash
set -euo pipefail

# Deploy WissAI backend and frontend containers to Google Cloud Run.
#
# This script creates no Google Cloud APIs, projects, service accounts, or
# Artifact Registry repositories. Enable APIs and create the repository only
# after explicit owner approval.
#
# Required environment variables:
#   GCP_PROJECT_ID
#   GCP_REGION
#   ARTIFACT_REPOSITORY
#   BACKEND_SERVICE_NAME
#   FRONTEND_SERVICE_NAME
#   IMAGE_TAG
#   APP_ENV
#   WISSAI_MODE
#   LOG_LEVEL
#   MAX_UPLOAD_ROWS
#   DEMO_MAX_WINDOWS
#   WISSAI_PROXY_TOKEN
#   CONFIRM_CLOUD_RUN_DEPLOY=YES
#
# Example values:
#   export GCP_PROJECT_ID="my-gcp-project"
#   export GCP_REGION="us-central1"
#   export ARTIFACT_REPOSITORY="wissai"
#   export BACKEND_SERVICE_NAME="wissai-api"
#   export FRONTEND_SERVICE_NAME="wissai-frontend"
#   export IMAGE_TAG="c166474"
#   export APP_ENV="production"
#   export WISSAI_MODE="public_classroom"
#   export LOG_LEVEL="INFO"
#   export MAX_UPLOAD_ROWS="5000"
#   export DEMO_MAX_WINDOWS="25"
#   export WISSAI_PROXY_TOKEN="<shared-random-proxy-token>"
#   export CONFIRM_CLOUD_RUN_DEPLOY="YES"
#
# If APIs or the Artifact Registry repository are missing, run the required
# gcloud setup commands manually after confirming cloud costs and ownership.

require_env() {
  local name="$1"
  if [[ -z "${!name:-}" ]]; then
    echo "Missing required environment variable: ${name}" >&2
    exit 1
  fi
}

require_command() {
  local name="$1"
  if ! command -v "${name}" >/dev/null 2>&1; then
    echo "Required command is not available on PATH: ${name}" >&2
    exit 1
  fi
}

required_env_vars=(
  GCP_PROJECT_ID
  GCP_REGION
  ARTIFACT_REPOSITORY
  BACKEND_SERVICE_NAME
  FRONTEND_SERVICE_NAME
  IMAGE_TAG
  APP_ENV
  WISSAI_MODE
  LOG_LEVEL
  MAX_UPLOAD_ROWS
  DEMO_MAX_WINDOWS
  WISSAI_PROXY_TOKEN
  CONFIRM_CLOUD_RUN_DEPLOY
)

for env_var in "${required_env_vars[@]}"; do
  require_env "${env_var}"
done

if [[ "${CONFIRM_CLOUD_RUN_DEPLOY}" != "YES" ]]; then
  echo "Set CONFIRM_CLOUD_RUN_DEPLOY=YES only after confirming Cloud Run and Artifact Registry costs." >&2
  exit 1
fi

require_command gcloud
require_command docker

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/.." && pwd)"
cd "${repo_root}"

registry_host="${GCP_REGION}-docker.pkg.dev"
registry_path="${registry_host}/${GCP_PROJECT_ID}/${ARTIFACT_REPOSITORY}"
backend_image="${registry_path}/${BACKEND_SERVICE_NAME}:${IMAGE_TAG}"
frontend_image="${registry_path}/${FRONTEND_SERVICE_NAME}:${IMAGE_TAG}"

echo "Checking gcloud auth and project..."
active_account="$(gcloud auth list --filter=status:ACTIVE --format="value(account)")"
if [[ -z "${active_account}" ]]; then
  echo "gcloud is not authenticated. Run: gcloud auth login" >&2
  exit 1
fi

echo "Checking Artifact Registry repository exists..."
if ! gcloud artifacts repositories describe "${ARTIFACT_REPOSITORY}" \
  --location "${GCP_REGION}" \
  --project "${GCP_PROJECT_ID}" \
  --format="value(name)" >/dev/null; then
  echo "Artifact Registry repository was not found." >&2
  echo "Create it manually after approval:" >&2
  echo "gcloud artifacts repositories create ${ARTIFACT_REPOSITORY} --repository-format=docker --location=${GCP_REGION} --project=${GCP_PROJECT_ID}" >&2
  exit 1
fi

echo "Configuring Docker authentication for ${registry_host}..."
gcloud auth configure-docker "${registry_host}" --quiet

echo "Building backend image: ${backend_image}"
docker build -t "${backend_image}" .

echo "Building frontend image: ${frontend_image}"
docker build -f frontend/Dockerfile -t "${frontend_image}" frontend

echo "Pushing backend image..."
docker push "${backend_image}"

echo "Pushing frontend image..."
docker push "${frontend_image}"

backend_env_vars="APP_ENV=${APP_ENV},WISSAI_MODE=${WISSAI_MODE},LOG_LEVEL=${LOG_LEVEL},MAX_UPLOAD_ROWS=${MAX_UPLOAD_ROWS},DEMO_MAX_WINDOWS=${DEMO_MAX_WINDOWS},WISSAI_REQUIRE_PROXY_TOKEN=true,WISSAI_ENABLE_DOCS=false,WISSAI_ALLOWED_HOSTS=*.run.app,WISSAI_PROXY_TOKEN=${WISSAI_PROXY_TOKEN}"

echo "Deploying backend Cloud Run service: ${BACKEND_SERVICE_NAME}"
gcloud run deploy "${BACKEND_SERVICE_NAME}" \
  --image "${backend_image}" \
  --project "${GCP_PROJECT_ID}" \
  --region "${GCP_REGION}" \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars "${backend_env_vars}" \
  --quiet

backend_url="$(gcloud run services describe "${BACKEND_SERVICE_NAME}" \
  --project "${GCP_PROJECT_ID}" \
  --region "${GCP_REGION}" \
  --platform managed \
  --format="value(status.url)")"

if [[ -z "${backend_url}" ]]; then
  echo "Backend deployment completed but no Cloud Run URL was returned." >&2
  exit 1
fi

frontend_env_vars="WISSAI_API_BASE_URL=${backend_url},WISSAI_PROXY_TOKEN=${WISSAI_PROXY_TOKEN},WISSAI_PROXY_MAX_BODY_BYTES=1000000,NODE_ENV=production,NEXT_TELEMETRY_DISABLED=1"

echo "Deploying frontend Cloud Run service: ${FRONTEND_SERVICE_NAME}"
gcloud run deploy "${FRONTEND_SERVICE_NAME}" \
  --image "${frontend_image}" \
  --project "${GCP_PROJECT_ID}" \
  --region "${GCP_REGION}" \
  --platform managed \
  --allow-unauthenticated \
  --port 3000 \
  --set-env-vars "${frontend_env_vars}" \
  --quiet

frontend_url="$(gcloud run services describe "${FRONTEND_SERVICE_NAME}" \
  --project "${GCP_PROJECT_ID}" \
  --region "${GCP_REGION}" \
  --platform managed \
  --format="value(status.url)")"

if [[ -z "${frontend_url}" ]]; then
  echo "Frontend deployment completed but no Cloud Run URL was returned." >&2
  exit 1
fi

echo
echo "WissAI Cloud Run deployment complete."
echo "Backend URL:  ${backend_url}"
echo "Frontend URL: ${frontend_url}"
echo
echo "Run hosted smoke validation:"
echo "python scripts/smoke_hosted_platform.py --backend-url \"${backend_url}\" --frontend-url \"${frontend_url}\""

if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
  {
    echo "backend_url=${backend_url}"
    echo "frontend_url=${frontend_url}"
    echo "backend_image=${backend_image}"
    echo "frontend_image=${frontend_image}"
  } >>"${GITHUB_OUTPUT}"
fi
