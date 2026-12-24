output "ml_model_bucket_name" {
  description = "Provisioned private Amazon S3 bucket name for ML models"
  value       = aws_s3_bucket.ml_models.id
}

output "ml_model_bucket_arn" {
  description = "ARN of the provisioned ML model S3 bucket"
  value       = aws_s3_bucket.ml_models.arn
}
