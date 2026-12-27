#!/usr/bin/env bash
# Creates what the agent works with: two buckets and a table. Safe to run again.
#
#     samples/setup.sh my-project
set -euo pipefail

PROJECT=${1:?"Which project? For example: samples/setup.sh my-project"}
cd "$(dirname "$0")"

echo "1/3  Switching on the Google Cloud services"
gcloud services enable aiplatform.googleapis.com cloudbuild.googleapis.com \
    run.googleapis.com cloudresourcemanager.googleapis.com \
    storage.googleapis.com bigquery.googleapis.com modelarmor.googleapis.com \
    --project="$PROJECT"

echo "2/3  A bucket for the incidents, and one for the postmortems"
for BUCKET in "gs://$PROJECT-incidents" "gs://$PROJECT-postmortems"; do
    gcloud storage buckets describe "$BUCKET" > /dev/null 2>&1 ||
        gcloud storage buckets create "$BUCKET" --project="$PROJECT" \
            --location=europe-west1 --uniform-bucket-level-access
done
gcloud storage cp -r INC-2031 INC-2058 "gs://$PROJECT-incidents/"

echo "3/3  The table with the figures of the incidents"
bq --project_id="$PROJECT" --location=europe-west1 mk --force --dataset shop
bq --project_id="$PROJECT" load --replace --autodetect --source_format=CSV \
    shop.incidents incidents.csv

echo "Done."
