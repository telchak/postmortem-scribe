#!/usr/bin/env bash
# Puts the deployed postmortem agent on the lists it needs. Parts 6 and 7 explain
# each of these permissions. Safe to run again.
#
#     samples/allow.sh my-project "principal://agents.global..."
set -euo pipefail

PROJECT=${1:?"Which project? For example: samples/allow.sh my-project \"\$AGENT\""}
AGENT=${2:?"Which agent? Give the name that the deploy command printed after \"Agent Identity:\""}

echo "1/5  Using Google's MCP servers"
gcloud projects add-iam-policy-binding "$PROJECT" --condition=None \
    --member="$AGENT" --role="roles/mcp.toolUser" > /dev/null

echo "2/5  Reading the files of the incidents"
gcloud storage buckets add-iam-policy-binding "gs://$PROJECT-incidents" \
    --member="$AGENT" --role="roles/storage.objectViewer" > /dev/null

echo "3/5  Reading the table of the incidents"
gcloud projects add-iam-policy-binding "$PROJECT" --condition=None \
    --member="$AGENT" --role="roles/bigquery.jobUser" > /dev/null
bq --project_id="$PROJECT" add-iam-policy-binding \
    --member="$AGENT" --role="roles/bigquery.dataViewer" shop.incidents > /dev/null

echo "4/5  Using the scanner"
gcloud projects add-iam-policy-binding "$PROJECT" --condition=None \
    --member="$AGENT" --role="roles/modelarmor.user" > /dev/null

echo "5/5  Adding a file to the postmortems"
gcloud storage buckets add-iam-policy-binding "gs://$PROJECT-postmortems" \
    --member="$AGENT" --role="roles/storage.objectCreator" > /dev/null

echo "Done. A new permission takes a few minutes to be known everywhere."
