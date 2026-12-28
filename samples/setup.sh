#!/usr/bin/env bash
# Creates what the agent works with: two buckets, a table, and the settings of its
# scanner. Safe to run again.
#
#     samples/setup.sh my-project
set -euo pipefail

PROJECT=${1:?"Which project? For example: samples/setup.sh my-project"}
cd "$(dirname "$0")"

echo "1/4  Switching on the Google Cloud services"
gcloud services enable aiplatform.googleapis.com cloudbuild.googleapis.com \
    run.googleapis.com cloudresourcemanager.googleapis.com \
    storage.googleapis.com bigquery.googleapis.com modelarmor.googleapis.com \
    agentregistry.googleapis.com \
    --project="$PROJECT"

echo "2/4  A bucket for the incidents, and one for the postmortems"
for BUCKET in "gs://$PROJECT-incidents" "gs://$PROJECT-postmortems"; do
    gcloud storage buckets describe "$BUCKET" > /dev/null 2>&1 ||
        gcloud storage buckets create "$BUCKET" --project="$PROJECT" \
            --location=europe-west1 --uniform-bucket-level-access
done
gcloud storage cp -r INC-2031 INC-2058 "gs://$PROJECT-incidents/"

echo "3/4  The table with the figures of the incidents"
bq --project_id="$PROJECT" --location=europe-west1 mk --force --dataset shop
bq --project_id="$PROJECT" load --replace --autodetect --source_format=CSV \
    shop.incidents incidents.csv

echo "4/4  The settings of the scanner, Model Armor"
export CLOUDSDK_API_ENDPOINT_OVERRIDES_MODELARMOR=https://modelarmor.europe-west1.rep.googleapis.com/
TEMPLATE=(postmortem-scribe --project="$PROJECT" --location=europe-west1)
gcloud model-armor templates describe "${TEMPLATE[@]}" > /dev/null 2>&1 ||
    gcloud model-armor templates create "${TEMPLATE[@]}" \
        --pi-and-jailbreak-filter-settings-enforcement=enabled \
        --pi-and-jailbreak-filter-settings-confidence-level=medium-and-above \
        --malicious-uri-filter-settings-enforcement=enabled

echo "Done."
