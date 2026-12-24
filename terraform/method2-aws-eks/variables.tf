variable "aws_region" {
  description = "AWS region for the ML model artifact bucket"
  type        = string
  default     = "ap-south-1"
}

variable "model_bucket_name" {
  description = "Globally unique Amazon S3 bucket name for ML models and AIOps reports"
  type        = string
  default     = "srinutechguru-cap05-ml-models-prod"
}
