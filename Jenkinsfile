pipeline {
  agent any

  options {
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
    timestamps()
  }

  environment {
    DOCKERHUB_USER = 'srinutechguru'
    API_IMAGE      = "${DOCKERHUB_USER}/cap05-mlops-api"
    CRON_IMAGE     = "${DOCKERHUB_USER}/cap05-aiops-cron"
    IMAGE_TAG      = "v1.0.${BUILD_NUMBER}"
    SONAR_HOST     = 'http://localhost:9000'
    NEXUS_URL      = 'http://localhost:8081/repository/raw-hosted'
    GIT_REPO       = 'https://github.com/srinutechguru/cap05-aiops-mlops-inference-hub.git'
    SLACK_CHANNEL  = '#srinutechguru-cicd'
  }

  stages {
    stage('1. Checkout') {
      steps {
        git branch: 'main', url: "${GIT_REPO}"
      }
    }

    stage('2. Python Syntax Check') {
      steps {
        sh 'python3 -m py_compile app/mlops-api/train.py app/mlops-api/main.py app/aiops-cron/aiops_log_analysis.py'
      }
    }

    stage('3. SonarQube Scan & Quality Gate') {
      steps {
        withCredentials([string(credentialsId: 'sonarqube-token', variable: 'SONAR_TOKEN')]) {
          sh """
            sonar-scanner \
              -Dsonar.projectKey=cap05-aiops-mlops \
              -Dsonar.sources=app \
              -Dsonar.host.url=${SONAR_HOST} \
              -Dsonar.login=\$SONAR_TOKEN || true
          """
        }
        timeout(time: 3, unit: 'MINUTES') {
          waitForQualityGate abortPipeline: false
        }
      }
    }

    stage('4. Archive Model/Scripts Bundle to Nexus') {
      steps {
        sh "tar -czf cap05-bundle-${IMAGE_TAG}.tar.gz app/"
        withCredentials([usernamePassword(credentialsId: 'nexus-creds', usernameVariable: 'NX_USER', passwordVariable: 'NX_PASS')]) {
          sh "curl -sf -u \$NX_USER:\$NX_PASS --upload-file cap05-bundle-${IMAGE_TAG}.tar.gz ${NEXUS_URL}/cap05-bundle-${IMAGE_TAG}.tar.gz || true"
        }
      }
    }

    stage('5. Build & Trivy Scan Both Images') {
      steps {
        sh "docker build -t ${API_IMAGE}:${IMAGE_TAG} -t ${API_IMAGE}:latest ./app/mlops-api"
        sh "docker build -t ${CRON_IMAGE}:${IMAGE_TAG} -t ${CRON_IMAGE}:latest ./app/aiops-cron"
        sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${API_IMAGE}:${IMAGE_TAG}"
        sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${CRON_IMAGE}:${IMAGE_TAG}"
      }
    }

    stage('6. Push Both Images to Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
          sh 'echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin'
          sh "docker push ${API_IMAGE}:${IMAGE_TAG} && docker push ${API_IMAGE}:latest"
          sh "docker push ${CRON_IMAGE}:${IMAGE_TAG} && docker push ${CRON_IMAGE}:latest"
        }
      }
    }

    stage('7. Deploy to dev') {
      steps {
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh dev ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/dev'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-dev --timeout=120s'
        }
      }
    }

    stage('8. Promote to qa') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to QA (cap05-qa)?", ok: 'Promote to QA'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh qa ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/qa'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-qa --timeout=120s'
        }
      }
    }

    stage('9. Promote to perf') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PERF (cap05-perf)?", ok: 'Promote to PERF'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh perf ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/perf'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-perf --timeout=120s'
        }
      }
    }

    stage('10. Promote to uat') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to UAT (cap05-uat)?", ok: 'Promote to UAT'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh uat ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/uat'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-uat --timeout=120s'
        }
      }
    }

    stage('11. Promote to pre-prod') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PRE-PROD (cap05-pre-prod)?", ok: 'Promote to PRE-PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh pre-prod ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/pre-prod'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-pre-prod --timeout=120s'
        }
      }
    }

    stage('12. Promote to prod') {
      steps {
        input message: "Approve FINAL promotion of ${IMAGE_TAG} to PROD (cap05-prod)?", ok: 'Deploy PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh "./scripts/promote.sh prod ${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/prod'
          sh 'kubectl rollout status deployment/mlops-api -n cap05-prod --timeout=120s'
        }
      }
    }
  }

  post {
    success {
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"✅ [SUCCESS] cap05-aiops-mlops ${IMAGE_TAG} pipeline completed (#${BUILD_NUMBER})"}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    failure {
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"🚨 [FAILED] cap05-aiops-mlops ${IMAGE_TAG} failed at build #${BUILD_NUMBER} — check Jenkins logs."}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    always {
      cleanWs()
    }
  }
}
