#!/bin/bash

: <<'END'
################################################################################
Copyright (C) 2024 Google LLC

Licensed under the Apache License, Version 2.0 (the "License"); you may not
use this file except in compliance with the License. You may obtain a copy of
the License at

https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
License for the specific language governing permissions and limitations under
the License.
################################################################################
END

# Exit immediately if a command exits with a non-zero status.
set -e
# Treat unset variables as an error when substituting.
set -u

# Record the start time of the script.
START_TIME=$SECONDS

###############################################################################
################ EDIT THIS SECTION BEFORE RUNNING THE SCRIPT ##################
# Globals
GCP_ZONE=---GCP_ZONE---
_GCP_PROJECT=---GCP_PROJECT---
_GCP_REGION=---GCP_REGION---
# The service name is the main configuration string for gcp infra
_SERVICE_NAME=---SERVICE_NAME---
_IMAGE_NAME=${_SERVICE_NAME} # Explicitly define the image name
# The full hostname of your Cloud Run service.
# The private IP address of your Cloud SQL instance, as requested.
# The custom domain and the Cloud Run service URL, comma-separated.
_ALLOWED_HOSTS="---ALLOWED_HOSTS---"
_DB_PRIVATE_IP="---DB_PRIVATE_IP---"
# Project media and configuration settings from your local .env file
_PROJECT_MEDIA_GCS_BUCKET="---PROJECT_MEDIA_GCS_BUCKET---"
_PROJECT_MEDIA_GCS_ROOT_FOLDER="---PROJECT_MEDIA_GCS_ROOT_FOLDER---"
_PROJECT_GCS_CONFIG_FOLDER="---PROJECT_GCS_CONFIG_FOLDER---"
_PROJECT_GCS_CONFIG_FILENAME="---PROJECT_GCS_CONFIG_FILENAME---"
# BigQuery and Auth settings from your local .env file
_BIGQUERY_DATASET_ID="---BIGQUERY_DATASET_ID---"
_DB_NAME="---DB_NAME---"
_PREFERRED_GEMINI_MODEL="---PREFERRED_GEMINI_MODEL---"
# Comma-separated list of emails to be granted superuser access via IAP.
_IAP_ADMIN_EMAILS="---IAP_ADMIN_EMAILS---"
# locally developing with multiple chrome profiles? 
# Use '0' for the default user profile in production - 
# this adds your-gcp-url?authuser=X if you are developing from your third auth profile in chrome like I was... 
_GCS_AUTH_USER_OVERRIDE=0 
_VPC_CONNECTOR="---VPC_CONNECTOR---" # I can't believe I misspelled this:
# Use 'private-ranges-only' to allow direct internet access for services like the
# Cloud SQL Auth Proxy. With a private IP on Cloud SQL, all traffic should be
# routed through the VPC for security and consistency.
_VPC_EGRESS="all-traffic"
export _URI_PATH=/

###############################################################################
## READ THIS @_@

# @schiele - added a step to perform the API enablements and IAM binding - hope I got 'em all...'
# run "build.sh -prep" the first time
# Check for a '-prep' flag to run initial setup steps.
PREP_STEPS=false
if [[ "${1:-}" == "-prep" ]]; then
  PREP_STEPS=true
  echo "'-prep' flag detected. Initial setup steps will be executed."
fi

# Set Default Project
echo "Ensuring gcloud is configured for project: ${_GCP_PROJECT}"
gcloud config set project "${_GCP_PROJECT}"

# Get Default Project ID
PROJECT_ID=${_GCP_PROJECT}
PROJECT_NUMBER=$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')
SERVICE_ACCOUNT=${PROJECT_NUMBER}-compute@developer.gserviceaccount.com
echo "Using project ID: ${PROJECT_ID}, project number: ${PROJECT_NUMBER}"


if [[ "${PREP_STEPS}" == "true" ]]; then
  
  # Set Default Service Account
  gcloud auth application-default set-quota-project "${PROJECT_ID}"
  
  # Set Default Region and Zone
  echo "Setting Default Region and Zone"
  gcloud compute project-info add-metadata \
  --metadata google-compute-default-region="${_GCP_REGION}",google-compute-default-zone="${GCP_ZONE}"
  
  gcloud config set compute/zone ${GCP_ZONE}
  gcloud config set run/region ${_GCP_REGION}
  gcloud config set run/platform managed
  
  # Ensure required APIs are enabled
  echo "Enabling APIs"
  gcloud services enable run.googleapis.com \
  cloudfunctions.googleapis.com \
  cloudbuild.googleapis.com \
  logging.googleapis.com \
  compute.googleapis.com \
  sqladmin.googleapis.com \
  storage-api.googleapis.com \
  beyondcorp.googleapis.com \
  aiplatform.googleapis.com \
  artifactregistry.googleapis.com
  
  echo "Creating Artifact Registry repository if it doesn't exist..."
  gcloud artifacts repositories describe ${_SERVICE_NAME} --location=${_GCP_REGION} --project=${PROJECT_ID} >/dev/null 2>&1 || \
    gcloud artifacts repositories create ${_SERVICE_NAME} \
      --repository-format=docker \
      --location=${_GCP_REGION} \
      --description="Docker repository for the ${_SERVICE_NAME} service." \
      --project=${PROJECT_ID}

  echo "Granting Cloud Build permissions to push to Artifact Registry and deploy to Cloud Run"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" --member="serviceAccount:${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com" --role="roles/artifactregistry.writer"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com" \
  --role="roles/run.admin"
  
  echo "Granting CloudRun invoker to the running service account to call other functions"
  gcloud iam service-accounts add-iam-policy-binding \
  "${SERVICE_ACCOUNT}" \
  --member="serviceAccount:${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com" \
  --role="roles/iam.serviceAccountUser"
  
  echo "Granting CloudRun invoker to IAP proxy.  This is important as IAP will not work without this step"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:service-${PROJECT_NUMBER}@gcp-sa-iap.iam.gserviceaccount.com" \
  --role="roles/run.invoker"

  echo "Granting the service account permission to read from Vertex AI Search datastores"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/discoveryengine.viewer"

  echo "Granting the service account permission to sign URLs and tokens"
  gcloud iam service-accounts add-iam-policy-binding \
    "${SERVICE_ACCOUNT}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/iam.serviceAccountTokenCreator" \
    --project="${PROJECT_ID}"

  echo "Granting the service account permissions for application resources (GCS, BigQuery, Vertex AI)"
  # GCS: Allow reading/writing to the media and static file buckets
  gcloud storage buckets add-iam-policy-binding gs://${_PROJECT_MEDIA_GCS_BUCKET} \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/storage.objectAdmin"

  # BigQuery: Allow reading and writing data to the dataset
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/bigquery.dataEditor"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/bigquery.jobUser"

  # Vertex AI: Allow using AI Platform services
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/aiplatform.user"

  echo "Granting the service account Cloud SQL Client role"
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/cloudsql.client"


fi
  
echo "🚢 Starting deployment via Cloud Build..."

# Define all substitutions for cloudbuild.yaml
# This keeps all deployment configuration in one place.
gcloud builds submit --config cloudbuild.yaml --substitutions="\
_GCP_REGION=${_GCP_REGION},\
_SERVICE_NAME=${_SERVICE_NAME},\
_IMAGE_NAME=${_IMAGE_NAME},\
_DB_HOST=${_DB_PRIVATE_IP},\
_ALLOWED_HOSTS=${_ALLOWED_HOSTS},\
_VPC_CONNECTOR=${_VPC_CONNECTOR},\
_VPC_EGRESS=${_VPC_EGRESS},\
_DB_NAME=${_DB_NAME},\
_BIGQUERY_DATASET_ID=${_BIGQUERY_DATASET_ID},\
_PREFERRED_GEMINI_MODEL=${_PREFERRED_GEMINI_MODEL},\
_PROJECT_MEDIA_GCS_BUCKET=${_PROJECT_MEDIA_GCS_BUCKET},\
_PROJECT_MEDIA_GCS_ROOT_FOLDER=${_PROJECT_MEDIA_GCS_ROOT_FOLDER},\
_PROJECT_GCS_CONFIG_FOLDER=${_PROJECT_GCS_CONFIG_FOLDER},\
_PROJECT_GCS_CONFIG_FILENAME=${_PROJECT_GCS_CONFIG_FILENAME},\
_GCS_AUTH_USER_OVERRIDE=${_GCS_AUTH_USER_OVERRIDE},\
_IAP_ADMIN_EMAILS=${_IAP_ADMIN_EMAILS}"


# Calculate and display the total execution time.
ELAPSED_TIME=$(($SECONDS - $START_TIME))
MINUTES=$(($ELAPSED_TIME / 60))
SECONDS_REMAINDER=$(($ELAPSED_TIME % 60))

echo "✅ Deployment complete! Total time: ${MINUTES}m ${SECONDS_REMAINDER}s."
