# ADR 0003: Use Azure Container Registry remote builds

- Status: Accepted
- Date: 2026-08-21

## Context

Local Docker Desktop is not an approved development dependency. The deployment still requires a
reproducible OCI image and an enterprise registry that integrates with managed identity and Azure
Container Apps.

## Decision

Provision Azure Container Registry through Azure Verified Modules and build images with ACR Tasks
using `az acr build`. Tag images with the Git commit SHA. Container Apps pulls from ACR using a
user-assigned managed identity with `AcrPull`; registry admin credentials and long-lived GitHub
credentials are prohibited.

## Consequences

- A local Docker daemon is not required.
- Remote builds incur ACR task usage and require Azure connectivity and RBAC.
- The registry must be provisioned before the first image build, followed by the full deployment.
- Pull requests continue to validate source and Bicep without publishing images.
- Environment promotion references an existing immutable tag or digest rather than rebuilding.
