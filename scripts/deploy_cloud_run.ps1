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
#   $env:GCP_PROJECT_ID="my-gcp-project"
#   $env:GCP_REGION="us-central1"
#   $env:ARTIFACT_REPOSITORY="wissai"
#   $env:BACKEND_SERVICE_NAME="wissai-api"
#   $env:FRONTEND_SERVICE_NAME="wissai-frontend"
#   $env:IMAGE_TAG="c166474"
#   $env:APP_ENV="production"
#   $env:WISSAI_MODE="public_classroom"
#   $env:LOG_LEVEL="INFO"
#   $env:MAX_UPLOAD_ROWS="5000"
#   $env:DEMO_MAX_WINDOWS="25"
#   $env:WISSAI_PROXY_TOKEN="<shared-random-proxy-token>"
#   $env:CONFIRM_CLOUD_RUN_DEPLOY="YES"
#
# If APIs or the Artifact Registry repository are missing, run the required
# gcloud setup commands manually after confirming cloud costs and ownership.

$ErrorActionPreference = "Stop"

function Require-Env {
    param([string]$Name)
    $Value = [Environment]::GetEnvironmentVariable($Name)
    if ([string]::IsNullOrWhiteSpace($Value)) {
        throw "Missing required environment variable: $Name"
    }
    return $Value
}

function Require-Command {
    param([string]$Name)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Required command is not available on PATH: $Name"
    }
}

function Invoke-Checked {
    param(
        [string]$Command,
        [string[]]$Arguments
    )
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $Command $($Arguments -join ' ')"
    }
}

$GcpProjectId = Require-Env "GCP_PROJECT_ID"
$GcpRegion = Require-Env "GCP_REGION"
$ArtifactRepository = Require-Env "ARTIFACT_REPOSITORY"
$BackendServiceName = Require-Env "BACKEND_SERVICE_NAME"
$FrontendServiceName = Require-Env "FRONTEND_SERVICE_NAME"
$ImageTag = Require-Env "IMAGE_TAG"
$AppEnv = Require-Env "APP_ENV"
$WissaiMode = Require-Env "WISSAI_MODE"
$LogLevel = Require-Env "LOG_LEVEL"
$MaxUploadRows = Require-Env "MAX_UPLOAD_ROWS"
$DemoMaxWindows = Require-Env "DEMO_MAX_WINDOWS"
$WissaiProxyToken = Require-Env "WISSAI_PROXY_TOKEN"
$ConfirmDeploy = Require-Env "CONFIRM_CLOUD_RUN_DEPLOY"

if ($ConfirmDeploy -ne "YES") {
    throw "Set CONFIRM_CLOUD_RUN_DEPLOY=YES only after confirming Cloud Run and Artifact Registry costs."
}

Require-Command "gcloud"
Require-Command "docker"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

$RegistryHost = "$GcpRegion-docker.pkg.dev"
$RegistryPath = "$RegistryHost/$GcpProjectId/$ArtifactRepository"
$BackendImage = "$RegistryPath/$BackendServiceName`:$ImageTag"
$FrontendImage = "$RegistryPath/$FrontendServiceName`:$ImageTag"

Write-Host "Checking gcloud auth and project..."
$ActiveAccount = (& gcloud auth list --filter=status:ACTIVE --format="value(account)")
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($ActiveAccount)) {
    throw "gcloud is not authenticated. Run: gcloud auth login"
}

Write-Host "Checking Artifact Registry repository exists..."
& gcloud artifacts repositories describe $ArtifactRepository `
    --location $GcpRegion `
    --project $GcpProjectId `
    --format="value(name)" | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "Artifact Registry repository was not found. Create it manually after approval: gcloud artifacts repositories create $ArtifactRepository --repository-format=docker --location=$GcpRegion --project=$GcpProjectId"
}

Write-Host "Configuring Docker authentication for $RegistryHost..."
Invoke-Checked "gcloud" @("auth", "configure-docker", $RegistryHost, "--quiet")

Write-Host "Building backend image: $BackendImage"
Invoke-Checked "docker" @("build", "-t", $BackendImage, ".")

Write-Host "Building frontend image: $FrontendImage"
Invoke-Checked "docker" @("build", "-f", "frontend/Dockerfile", "-t", $FrontendImage, "frontend")

Write-Host "Pushing backend image..."
Invoke-Checked "docker" @("push", $BackendImage)

Write-Host "Pushing frontend image..."
Invoke-Checked "docker" @("push", $FrontendImage)

$BackendEnvVars = "APP_ENV=$AppEnv,WISSAI_MODE=$WissaiMode,LOG_LEVEL=$LogLevel,MAX_UPLOAD_ROWS=$MaxUploadRows,DEMO_MAX_WINDOWS=$DemoMaxWindows,WISSAI_REQUIRE_PROXY_TOKEN=true,WISSAI_ENABLE_DOCS=false,WISSAI_ALLOWED_HOSTS=*.run.app,WISSAI_PROXY_TOKEN=$WissaiProxyToken"

Write-Host "Deploying backend Cloud Run service: $BackendServiceName"
$BackendDeployArgs = @(
    "run", "deploy", $BackendServiceName,
    "--image", $BackendImage,
    "--project", $GcpProjectId,
    "--region", $GcpRegion,
    "--platform", "managed",
    "--allow-unauthenticated",
    "--port", "8080",
    "--set-env-vars", $BackendEnvVars,
    "--quiet"
)
Invoke-Checked "gcloud" $BackendDeployArgs

$BackendUrl = & gcloud run services describe $BackendServiceName `
    --project $GcpProjectId `
    --region $GcpRegion `
    --platform managed `
    --format="value(status.url)"
if ([string]::IsNullOrWhiteSpace($BackendUrl)) {
    throw "Backend deployment completed but no Cloud Run URL was returned."
}

Write-Host "Deploying frontend Cloud Run service: $FrontendServiceName"
$FrontendEnvVars = "WISSAI_API_BASE_URL=$BackendUrl,WISSAI_PROXY_TOKEN=$WissaiProxyToken,WISSAI_PROXY_MAX_BODY_BYTES=1000000,NODE_ENV=production,NEXT_TELEMETRY_DISABLED=1"
$FrontendDeployArgs = @(
    "run", "deploy", $FrontendServiceName,
    "--image", $FrontendImage,
    "--project", $GcpProjectId,
    "--region", $GcpRegion,
    "--platform", "managed",
    "--allow-unauthenticated",
    "--port", "3000",
    "--set-env-vars", $FrontendEnvVars,
    "--quiet"
)
Invoke-Checked "gcloud" $FrontendDeployArgs

$FrontendUrl = & gcloud run services describe $FrontendServiceName `
    --project $GcpProjectId `
    --region $GcpRegion `
    --platform managed `
    --format="value(status.url)"
if ([string]::IsNullOrWhiteSpace($FrontendUrl)) {
    throw "Frontend deployment completed but no Cloud Run URL was returned."
}

Write-Host ""
Write-Host "WissAI Cloud Run deployment complete."
Write-Host "Backend URL:  $BackendUrl"
Write-Host "Frontend URL: $FrontendUrl"
Write-Host ""
Write-Host "Run hosted smoke validation:"
Write-Host "python scripts/smoke_hosted_platform.py --backend-url `"$BackendUrl`" --frontend-url `"$FrontendUrl`""

if (-not [string]::IsNullOrWhiteSpace($env:GITHUB_OUTPUT)) {
    Add-Content -Path $env:GITHUB_OUTPUT -Value "backend_url=$BackendUrl"
    Add-Content -Path $env:GITHUB_OUTPUT -Value "frontend_url=$FrontendUrl"
    Add-Content -Path $env:GITHUB_OUTPUT -Value "backend_image=$BackendImage"
    Add-Content -Path $env:GITHUB_OUTPUT -Value "frontend_image=$FrontendImage"
}
