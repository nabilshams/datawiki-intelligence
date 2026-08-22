# Azure Container Registry build and deployment

DataWiki Intelligence uses Azure Container Registry Tasks for remote image builds. Developers and
GitHub-hosted runners do not need Docker Desktop or a local container daemon.

## Required configuration

- An Azure subscription selected in Azure CLI or supplied through GitHub environment variables.
- An existing resource group supplied as `AZURE_RESOURCE_GROUP`.
- Permission to deploy ACR and role assignments in that resource group.
- Permission to queue ACR builds and push repository manifests.
- GitHub environment variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`,
  `AZURE_SUBSCRIPTION_ID`, and `AZURE_RESOURCE_GROUP` for workload identity federation.

No registry admin account, username, password, or long-lived GitHub credential is used.

## Deployment sequence

1. Deploy `infra/bicep/registry.bicep`. This creates or updates the environment-specific ACR.
2. Run `az acr build` with an immutable commit tag. The source context is uploaded to ACR Tasks,
   which builds and stores the image remotely.
3. Deploy `infra/bicep/main.bicep` with the same `containerImageTag`.
4. The full deployment grants the Container App user-assigned identity `AcrPull` and configures
   the registry reference with that identity.
5. Probe the deployed `/health` and `/ready` endpoints.

For development, run:

```powershell
$tag = git rev-parse HEAD
$image = .\scripts\build_acr.ps1 `
  -ResourceGroup $env:AZURE_RESOURCE_GROUP `
  -EnvironmentName development `
  -ImageTag $tag

az deployment group create `
  --resource-group $env:AZURE_RESOURCE_GROUP `
  --template-file infra/bicep/main.bicep `
  --parameters environmentName=development containerImageTag=$tag
```

The PowerShell script stops if Azure CLI is missing or unauthenticated. It never runs `az login`
on the user's behalf.

## Production controls

Production uses Premium ACR, disables the admin account and anonymous pull, disables export,
enables retention and zone redundancy, and allows ACR Tasks to bypass registry network rules.
Private endpoint and private DNS identifiers remain customer-supplied deployment decisions.
Production deployment still requires an explicit GitHub environment approval and must use an
image digest or immutable, promotion-approved tag.
