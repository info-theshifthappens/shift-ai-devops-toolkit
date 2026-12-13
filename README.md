# Shift AI DevOps Toolkit

An independent open-source starter toolkit for AWS and Azure artifact deployment, cloud cost analysis, infrastructure as code and container-based development. Maintained under the proposed Shift Happens Technologies project. Initial release candidate: 0.1.0. No client code is included.

## Quick start

Requires Python 3.10+; no runtime Python dependencies. Cloud CLI, Terraform, Docker and Kubernetes are optional and only required for their respective examples.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -e .
shift-devops --help
shift-devops cost examples/costs.csv
shift-devops scan terraform
python -m unittest discover -s tests -v
```

## Features

| Feature | Implementation |
| --- | --- |
| AWS and Azure deployment | CLI wrappers for private S3 and Blob Storage artifact uploads; preview by default |
| Cloud cost optimizer | Normalized CSV totals, ranked services and rule-based recommendations; opt-in OpenAI analysis |
| Terraform | Private encrypted AWS S3 bucket and private Azure storage container examples |
| Security scanning | Local heuristic checks for key patterns, broad CIDRs and privileged containers |
| CI/CD generation | Python test/build-check GitHub Actions workflow generator; no automatic cloud releases |
| Docker and Kubernetes | Non-root sample HTTP service, health checks, resource limits and internal Kubernetes service |

## Cost analysis

Prepare a normalized CSV with columns `provider,service,cost,currency`. AWS Cost Explorer and Azure Cost Management exports need to be transformed to this schema; use a consistent billing period and currency. The included data is synthetic. Do not commit actual invoices or account information.

```sh
shift-devops cost examples/costs.csv
```

Optional AI analysis sends aggregated service labels and costs to the OpenAI API. Check that labels do not contain sensitive names, and ensure you are authorized to transmit the data. Set `OPENAI_API_KEY` securely in your environment and choose an API model available to your account with `OPENAI_MODEL` or `--model`. API billing is separate from ChatGPT subscriptions.

```sh
shift-devops cost examples/costs.csv --ai --model YOUR_AVAILABLE_MODEL
```

The advice is informational, not verified savings. Utilization, workloads, commitments and reliability must be reviewed before acting. No resources are automatically modified.

## Provision private cloud storage

These examples create billable resources. Use sandbox accounts, set budgets and verify the active account/subscription. Terraform state can contain sensitive values; never commit it. Provider versions are constrained, not tested against live provider APIs in this package.

AWS: install Terraform and AWS CLI, authenticate using a permitted role or SSO, and verify `aws sts get-caller-identity`.

```sh
cd terraform/aws
cp terraform.tfvars.example terraform.tfvars
# Edit bucket_name to a globally unique name.
terraform init
terraform fmt -check
terraform validate
terraform plan -out=deploy.tfplan
# Review the plan, then explicitly apply if desired:
terraform apply deploy.tfplan
terraform output
cd ../..
```

Azure: install Azure CLI and Terraform, `az login`, select the intended subscription and set `ARM_SUBSCRIPTION_ID` to that subscription ID (required for the AzureRM 4.x workflow). The Terraform identity needs provisioning rights; the uploading identity needs Storage Blob Data Contributor at an appropriate scope. Role assignments may take time to propagate.

```sh
cd terraform/azure
cp terraform.tfvars.example terraform.tfvars
# Edit storage_account_name to a unique 3–24 character lowercase alphanumeric name.
terraform init
terraform fmt -check
terraform validate
terraform plan -out=deploy.tfplan
terraform apply deploy.tfplan
terraform output
cd ../..
```

## Deploy artifacts (dry run by default)

Use a dedicated build output directory, not your entire source tree. Never upload credentials or private source accidentally. These commands upload files, not a running website or container. Public access remains disabled. Replace destination names with Terraform outputs.

```sh
shift-devops deploy aws examples --bucket YOUR_BUCKET --region ap-south-1
shift-devops deploy azure examples --account YOUR_STORAGE --container artifacts
# Add --execute only after reviewing the source and destination.
```

AWS sync may update existing files; it does not delete remote files. Azure uploads do not overwrite existing blobs. The CLI uses your already authenticated cloud session. To clean up, review `terraform plan -destroy`, empty storage (including S3 object versions) if appropriate, then run `terraform destroy` only when certain no data is needed. Azure resource group deletion can delete everything in that group: use a dedicated group.

## Security checks

```sh
shift-devops scan terraform
shift-devops scan kubernetes
```

Exit codes: 0 no findings, 1 findings, 2 command/input error. The scanner reports path, line and rule without matched secret text. It skips large/non-text files and common generated directories; it is not a comprehensive vulnerability scanner. False positives and missed issues are possible. For deeper coverage, install trusted versions of Trivy and Gitleaks independently, and review their official usage before scanning.

## CI workflow generation

```sh
shift-devops pipeline --output .github/workflows/python-ci.yml
```

The generator never overwrites an existing file. This repository already includes `.github/workflows/ci.yml`, so you do not need another workflow here. Generated CI assumes a Python package with `tests/` and `shift_devops/`; adapt the compile step for other projects. CI runs tests and syntax checks, not production deployments. Review and pin third-party GitHub Actions to verified commit SHAs for production use. Cloud deployment CI with OIDC is a future enhancement.

## Docker & Kubernetes demo

```sh
docker build -t shift-demo:0.1.0 .
docker run --rm -p 127.0.0.1:8080:8080 shift-demo:0.1.0
# In a second terminal:
curl http://localhost:8080/healthz
```

For a local kind cluster, after building the image and installing kind/kubectl:

```sh
kind create cluster --name shift-demo
kind load docker-image shift-demo:0.1.0 --name shift-demo
kubectl --context kind-shift-demo apply -f kubernetes/deployment.yaml
kubectl --context kind-shift-demo rollout status deployment/shift-demo
kubectl --context kind-shift-demo port-forward service/shift-demo 8080:8080
# After testing, stop the port-forward and remove the demo cluster:
kind delete cluster --name shift-demo
```

For remote clusters, push an approved image to your registry, replace the manifest image with its immutable digest and configure image-pull authentication as needed. No public load balancer is created by this manifest.

## Project status

Early-stage starter project; no claims of existing users, stars, production readiness or validated cloud savings. Python unit tests are provided. Live cloud deployment, Docker image builds, cluster rollout and provider validation must be performed in an authorized environment. AI requests are optional and need credentials. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Roadmap

- Native AWS Cost Explorer and Azure Cost Management adapters.
- CI/CD deployment with AWS/Azure workload identity federation.
- Terraform modules for ECR/ACR, ECS and Kubernetes environments.
- Policy-as-code and dependency scanning integrations.
- Integration tests and community-driven improvements.

## License

MIT, subject to the copyright holder's approval before public release.
