output "created_namespaces" {
  description = "List of Terraform-managed Kubernetes namespaces for cap05-aiops-mlops-inference-hub"
  value       = [for ns in kubernetes_namespace.cap05_envs : ns.metadata[0].name]
}
