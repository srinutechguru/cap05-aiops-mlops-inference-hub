#!/usr/bin/env bash
set -euo pipefail

TAG="${1:-v1.0.0}"
CLUSTER="${KIND_CLUSTER:-cka}"
API_IMAGE="srinutechguru/cap05-mlops-api:${TAG}"
CRON_IMAGE="srinutechguru/cap05-aiops-cron:${TAG}"

echo "[1/2] Building ${API_IMAGE} and ${CRON_IMAGE}..."
docker build -t "${API_IMAGE}" -t "srinutechguru/cap05-mlops-api:latest" ./app/mlops-api
docker build -t "${CRON_IMAGE}" -t "srinutechguru/cap05-aiops-cron:latest" ./app/aiops-cron

echo "[2/2] Loading images into KinD cluster '${CLUSTER}'..."
kind load docker-image "${API_IMAGE}" "${CRON_IMAGE}" --name "${CLUSTER}"
echo "[OK] Built and loaded both Cap05 images into '${CLUSTER}'."
