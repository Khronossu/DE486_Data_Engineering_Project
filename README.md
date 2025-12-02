<h1>AWS Fraud Detection Data Pipeline (Terraform Deployment)</h1>

<h2>Overview</h2>

This repository contains Infrastructure-as-Code (IaC) definitions written in Terraform to deploy a fully automated, end-to-end data pipeline for fraud detection. The pipeline ingests raw data into S3, validates schema, processes and transforms data using AWS Glue, triggers ML predictions using Amazon SageMaker, and stores enriched fraud-classified records into DynamoDB.

The Terraform configuration provisions all required AWS resources, including:

* Amazon S3 (Landing, Processed, Curated buckets)
* AWS Lambda for schema validation and model inferenc
* AWS Glue Crawler + ETL Job
* Amazon SageMaker Model, Endpoint Configuration, Endpoint
* AWS DynamoDB final results table
* IAM Roles & Policies for Glue, Lambda, and SageMaker

Terraform does not deploy code scripts (Python files, Glue scripts, etc.).
Instead, users must upload these ZIP/script files to S3 beforehand and supply their S3 paths in terraform.tfvars.

<h2>1. Repository Structure</h2>

```
terraform/
│ main.tf
│ variables.tf
│ outputs.tf
│ terraform.tfvars (user-created)
│
├── s3.tf                # Landing / Processed / Curated S3 buckets
├── iam.tf               # IAM roles + policies
├── lambda.tf            # Lambda functions + S3 triggers
├── glue.tf              # Glue crawler + ETL job
├── dynamodb.tf          # Final DynamoDB table
└── sagemaker.tf         # SageMaker model + endpoint
```

<h2>2. Prerequisites</h2>

<h3>2.1 Required Tools</h3>

You must install the following before deploying:
Terraform	1.5+
AWS CLI	    v2+
Python 3.12(optional)	For creating Lambda ZIPs manually
ZIP utility	To compress Lambda code for upload

<h3>2.2 AWS Permissions Needed</h3>

The AWS account or IAM user running Terraform must have:

* S3: CreateBucket, PutBucketPolicy, PutObject
* IAM: CreateRole, AttachRolePolicy, PassRole
* Lambda: CreateFunction, AddPermission
* Glue: CreateCrawler, CreateJob
* SageMaker: CreateModel, CreateEndpoint
* DynamoDB: CreateTable

You may use AdministratorAccess if working in a sandbox environment.

<h2>3. Upload Required Artifacts Before Deployment</h2>
Terraform expects you to pre-upload:

<h3>3.1 Lambda Code ZIPs</h3>
You must upload:

```
schema_validator.zip
inference_lambda.zip
lambda_layer.zip
```

to an S3 deployment bucket you control.

```
Example:
s3://my-lambda-code-bucket/schema_validator.zip
s3://my-lambda-code-bucket/inference_lambda.zip
s3://my-lambda-code-bucket/lambda_layer.zip
```

<h3>3.2 Glue Script</h3>
Upload your ETL script (e.g., etl_transform.py) to S3:

```
s3://my-glue-script-bucket/etl/etl_transform.py
```

<h3>3.3 SageMaker Model Artifact</h3>
Upload your trained model:

model.tar.gz   (must contain XGBoost model + metadata)

```
Example:
s3://my-model-artifacts/fraud/model.tar.gz
```

Or train the model in SageMaker using provided JupyterNotebook file name: FraudDetectionXGB.ipynb

<h2>4. Terraform Configuration</h2>
<h3>4.1 Create terraform.tfvars</h3>

Terraform uses variables defined in variables.tf.
You must create a new file:

```
terraform.tfvars
```

Example Template:

```terraform
aws_region = "us-east-1"

landing_bucket     = "my-landing-bucket"
processed_bucket   = "my-processed-bucket"
curated_bucket     = "my-curated-bucket"

lambda_code_bucket      = "my-lambda-code-bucket"
schema_lambda_s3_key    = "schema_validator.zip"
inference_lambda_s3_key = "inference_lambda.zip"

glue_script_bucket = "my-glue-script-bucket"
glue_script_key    = "etl/etl_transform.py"

model_artifact_bucket = "my-model-artifacts"
model_artifact_key    = "fraud/model.tar.gz"

dynamodb_table_name = "fraud-detection-results"
```

All values must be updated to your environment.

<h2>5. Deployment Instructions</h2>

<h2>Follow these steps exactly.</h2>

<h3>Step 1 — Initialize Terraform</h3>

Run inside the terraform/ directory:

```
terraform init
```

This:
* download the AWS provider
* sets up the Terraform working directory

<h3>Step 2 Validate Configuration</h3>

```terraform
terraform validate
```

if you see:

```
Success! The configuration is valid.
```

you may continue.

<h3>Step 3 — Review Deployment Plan</h3>

```
terraform plan
````
You should see resources such as:
* 3 S3 buckets
* 2 Lambda functions
* 1 Glue crawler
* 1 Glue job
* 1 SageMaker model + endpoint
* DynamoDB table
* IAM roles

Verify everything looks correct.

<h3>Step 4 — Deploy</h3>

```
terraform apply
```

confirm with:
```
yes
```

Terraform will now provision the entire pipeline.

Expected deployment time:

* IAM roles: immediate
* S3 buckets: immediate
* DynamoDB table: immediate
* Lambda functions: < 1 min
* Glue job & crawler: < 30 sec
* SageMaker endpoint: 6–10 minutes

Once finished, Terraform will output:

```
Apply complete! Resources: XX added, 0 changed, 0 destroyed.
```

<h2>6. Post-Deployment Verification</h2>
<h3>6.1 Upload a test file to the Landing Bucket</h3>
Upload a CSV file:

```
s3://landing-bucket/input.csv
```

Lambda should automatically trigger and:
1. Validate schema
2. Write processed file to processed-bucket/

Within an hour (based on your schedule):
* Glue Crawler updates schema
* Glue Job transforms and outputs curated data
The final curated file triggers the inference Lambda:
* The lambda calls the SageMaker fraud model
* It writes the final record to DynamoDB

<h2>7. Redeploying Updated Code</h2>
Terraform manages infrastructure <b>only</b>, not code.

If you update Lambda Python code:
1. ZIP it again
2. Upload new ZIP to the same S3 path
3. Run:

```
terraform apply
```

Terraform will detect that the file was updated in S3 and update the Lambda function.

<h2>8. Destroying All Resources</h2>
To clean up all AWS resources:

```
terraform destroy
```

confirm with:
```
yes
```
This deletes:
* Buckets
* Lambdas
* IAM roles
* Glue jobs
* SageMaker endpoint
* DynamoDB table

Member list:
* 66102010179
* 66102010250
* 66102010251
* 66102010252