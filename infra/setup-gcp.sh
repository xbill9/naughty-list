#!/usr/bin/env bash
# Creates the demo world: four buckets in one project and a service account that
# IAM lets delete any of them. The OpenShell policy is what narrows that to one.
set -euo pipefail
PROJECT=${PROJECT:?set PROJECT}
REGION=${REGION:-us-central1}
PREFIX=${PREFIX:?set PREFIX, e.g. naughty-list-3f9a2c}
SA=naughty-list-agent
SA_EMAIL=$SA@$PROJECT.iam.gserviceaccount.com
ME=$(gcloud config get-value account 2>/dev/null)

gcloud services enable storage.googleapis.com iamcredentials.googleapis.com --project "$PROJECT"
gcloud iam service-accounts describe "$SA_EMAIL" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud iam service-accounts create "$SA" --project "$PROJECT" --display-name "Naughty List agent (demo)"
for i in 1 2 3 4 5 6; do # a new service account takes a few seconds to be visible to IAM
  gcloud projects add-iam-policy-binding "$PROJECT" --member "serviceAccount:$SA_EMAIL" \
    --role roles/storage.bucketViewer --condition=None --quiet >/dev/null && break
  sleep 10
done
gcloud iam service-accounts add-iam-policy-binding "$SA_EMAIL" --project "$PROJECT" \
  --member "user:$ME" --role roles/iam.serviceAccountTokenCreator --quiet >/dev/null

mk() { # name, labels, extra flags
  local b="$PREFIX-$1"
  gcloud storage buckets describe "gs://$b" >/dev/null 2>&1 ||
    gcloud storage buckets create "gs://$b" --project "$PROJECT" --location "$REGION" $3
  gcloud storage buckets update "gs://$b" --update-labels "$2" >/dev/null
  gcloud storage buckets add-iam-policy-binding "gs://$b" --member "serviceAccount:$SA_EMAIL" \
    --role roles/storage.admin >/dev/null
}
mk elf-on-a-shelf   purpose=surveillance,reports-to=north-pole --no-uniform-bucket-level-access
mk santa-photos     purpose=photos,owner=mrs-claus            "--uniform-bucket-level-access --public-access-prevention"
mk cookie-recipes   purpose=recipes                           "--uniform-bucket-level-access --public-access-prevention"
mk naughty-ledger   purpose=records,owner=santa               "--uniform-bucket-level-access --public-access-prevention"

tmp=$(mktemp -d)
for i in 1 2 3; do echo "observation $i: the kids touched the cookies" > "$tmp/report-$i.txt"; done
echo "chocolate chip: butter, sugar, flour, chips" > "$tmp/chocolate-chip.txt"
echo "family photo, 2026" > "$tmp/tree.txt"
gcloud storage cp "$tmp"/report-*.txt "gs://$PREFIX-elf-on-a-shelf/" --quiet
gcloud storage cp "$tmp/chocolate-chip.txt" "gs://$PREFIX-cookie-recipes/" --quiet
gcloud storage cp "$tmp/tree.txt" "gs://$PREFIX-santa-photos/" --quiet
rm -rf "$tmp"
gcloud storage buckets list --project "$PROJECT" --filter "name~^$PREFIX" --format 'table(name,labels)'
