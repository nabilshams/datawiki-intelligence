[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $ResourceGroup,

    [Parameter(Mandatory)]
    [ValidateSet('development', 'test', 'production')]
    [string] $EnvironmentName,

    [Parameter(Mandatory)]
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9._-]{6,127}$')]
    [string] $ImageTag,

    [string] $ResourcePrefix = 'datawiki'
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$registryTemplate = Join-Path $repositoryRoot 'infra/bicep/registry.bicep'

if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    throw 'Azure CLI is required. Install it, authenticate, and rerun this script.'
}

az account show --only-show-errors | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw 'Azure CLI is not authenticated. Run az login yourself, then rerun this script.'
}

$registryName = az deployment group create `
    --resource-group $ResourceGroup `
    --template-file $registryTemplate `
    --parameters environmentName=$EnvironmentName resourcePrefix=$ResourcePrefix `
    --query properties.outputs.registryName.value `
    --output tsv `
    --only-show-errors

if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($registryName)) {
    throw 'ACR bootstrap deployment did not return a registry name.'
}

Push-Location $repositoryRoot
try {
    az acr build `
        --registry $registryName `
        --image "datawiki-intelligence:$ImageTag" `
        --file Dockerfile `
        --only-show-errors `
        .

    if ($LASTEXITCODE -ne 0) {
        throw 'The remote ACR build failed.'
    }
}
finally {
    Pop-Location
}

Write-Output "$registryName.azurecr.io/datawiki-intelligence:$ImageTag"
