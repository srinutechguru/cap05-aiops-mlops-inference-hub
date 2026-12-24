locals {
  environments = toset(["dev", "qa", "perf", "uat", "pre-prod", "prod"])
}

resource "kubernetes_namespace" "cap05_envs" {
  for_each = local.environments

  metadata {
    name = "cap05-${each.key}"
    labels = {
      project     = "cap05-aiops-mlops"
      environment = each.key
      managed-by  = "terraform"
      owner       = "srinutechguru"
    }
  }
}
