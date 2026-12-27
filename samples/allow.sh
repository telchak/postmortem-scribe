#!/usr/bin/env bash
# Puts a deployed agent on the lists it needs to read the incidents. Part 6
# explains each of these permissions. Safe to run again.
#
#     samples/allow.sh my-project "principal://agents.global..."
set -euo pipefail

PROJECT=${1:?"Which project? For example: samples/allow.sh my-project \"\$AGENT\""}
AGENT=${2:?"Which agent? Give the name that the deploy command printed after \"Agent Identity:\""}

echo "1/3  Using Google's MCP servers"
gcloud projects add-iam-policy-binding "$PROJECT" --condition=None \
    --member="$AGENT" --role="roles/mcp.toolUser" > /dev/null

echo "2/3  Reading the files of the incidents"
gcloud storage buckets add-iam-policy-binding "gs://$PROJECT-incidents" \
    --member="$AGENT" --role="roles/storage.objectViewer" > /dev/null

echo "3/3  Reading the table of the incidents"
gcloud projects add-iam-policy-binding "$PROJECT" --condition=None \
    --member="$AGENT" --role="roles/bigquery.jobUser" > /dev/null
bq --project_id="$PROJECT" add-iam-policy-binding \
    --member="$AGENT" --role="roles/bigquery.dataViewer" shop.incidents > /dev/null

echo "Done. A new permission takes a few minutes to be known everywhere."
