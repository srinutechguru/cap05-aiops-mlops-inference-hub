What This Project Is & Real-Time Use Cases
What it does: Pairs real-time ML inference (FastAPI serving a trained RandomForestClassifier with /health, /predict, and Prometheus /metrics) alongside scheduled batch AIOps (a Kubernetes CronJob running IsolationForest log anomaly detection every 30 minutes with optional private Ollama qwen3:8b RCA summaries via host.docker.internal:11434).

Real-Time Use Cases:

Real-time healthcare, risk, or fraud scoring APIs behind auto-scaling Kubernetes Deployments.

Automated Kubernetes log anomaly detection to catch error spikes before outages.

Privacy-first local LLM root-cause summaries where production logs never leave your network.

Reproducible ML model and script promotion across dev → prod with full SonarQube, Nexus, and Trivy traceability.


Local (feature branch -> main) ──▶ GitHub (srinutechguru/cap05-aiops-mlops-inference-hub)
                                            │
                                            ▼ (Webhook / Poll)
                              Jenkins Controller (:8080)
  ┌─────────────────────────────────────────┼─────────────────────────────────────────┐
  │ 1. Checkout & Python Syntax Checks      │ 2. SonarQube SAST (:9000) + Quality Gate│
  │ 3. Archive Model/Scripts to Nexus(:8081)│ 4. Dual Multi-Stage Docker Builds+Trivy │
  │ 5. Push to Docker Hub (srinutechguru/*) │ 6. Kustomize (dev→qa→perf→uat→pre-prod→ │
  │                                         │    prod) + ArgoCD ApplicationSet        │
  └─────────────────────────────────────────┴─────────────────────────────────────────┘
                                            │
        ┌───────────────────────────────────┴───────────────────────────────────┐
        ▼                                                                       ▼
Method 1: Local Mac mini (OrbStack + KinD CKA)            Method 2: AWS Cloud (Terraform IaC)
  ├── Terraform (kubernetes provider: 6 namespaces)         ├── Terraform (S3 model bucket, encrypted)
  ├── MLOps API Pod (FastAPI :8000, /health, /metrics)      ├── AWS ALB Ingress (Public Subnets)
  ├── AIOps CronJob (IsolationForest every 30 min)          └── HPA Auto-Scaling (2–6 / 3–10 pods)
  └── Optional Ollama LLM (host.docker.internal:11434)


Complete Folder Structure:

cap05-aiops-mlops-inference-hub/
├── terraform/
│   ├── method1-local-kind/
│   │   ├── versions.tf
│   │   ├── main.tf
│   │   └── outputs.tf
│   └── method2-aws-eks/
│       ├── versions.tf
│       ├── variables.tf
│       ├── eks-s3.tf
│       └── outputs.tf
├── app/
│   ├── mlops-api/
│   │   ├── train.py
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── aiops-cron/
│       ├── aiops_log_analysis.py
│       ├── sample_logs.txt
│       ├── requirements.txt
│       └── Dockerfile
├── k8s/
│   ├── base/
│   │   ├── kustomization.yaml
│   │   ├── mlops-api.yaml
│   │   └── aiops-cronjob.yaml
│   └── overlays/
│       ├── dev/kustomization.yaml
│       ├── qa/kustomization.yaml
│       ├── perf/
│       │   ├── kustomization.yaml
│       │   └── hpa.yaml
│       ├── uat/kustomization.yaml
│       ├── pre-prod/
│       │   ├── kustomization.yaml
│       │   └── pdb.yaml
│       └── prod/
│           ├── kustomization.yaml
│           ├── hpa.yaml
│           ├── pdb.yaml
│           └── ingress-alb.yaml
├── argocd/
│   └── applicationset.yaml
├── scripts/
│   ├── build-and-load.sh
│   ├── promote.sh
│   ├── validate.sh
│   └── autofix.sh
├── docs/
│   ├── local_instructions_execution_validation.txt
│   ├── aws_terraform_execution_validation.txt
│   ├── jenkins_instructions_execution_validation.txt
│   └── jenkins.gitops_instructions_execution_validation.txt
├── sonar-project.properties
├── .env.example
├── .gitignore
├── .gitignore.example
├── Jenkinsfile
├── Jenkinsfile.gitops
└── README.md


# cap05-aiops-mlops-inference-hub

Production-grade **AIOps & MLOps Inference Hub** combining a real-time **FastAPI Random Forest Inference API** (`srinutechguru/cap05-mlops-api:v1.0.0`), a scheduled **`IsolationForest` AIOps Log Anomaly CronJob** (`srinutechguru/cap05-aiops-cron:v1.0.0`), and optional private **Ollama LLM (`qwen3:8b`)** root-cause analysis — provisioned with **Terraform** (**Method 1: Local KinD `cka`** and **Method 2: AWS S3 model bucket**), **Kustomize 6-environment overlays (`dev` → `prod`)**, **ArgoCD `ApplicationSet`**, and **Jenkins dual CI/CD pipelines**.

## Quick Start (Method 1: Local KinD)
```bash
cp .env.example .env
chmod +x scripts/*.sh
./scripts/autofix.sh
./scripts/validate.sh
cd terraform/method1-local-kind && terraform init && terraform apply -auto-approve && cd ../..
./scripts/build-and-load.sh v1.0.0
kubectl apply -k k8s/overlays/dev
