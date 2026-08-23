targetScope = 'resourceGroup'

@allowed(['development', 'test', 'production'])
param environmentName string
param location string = resourceGroup().location
@minLength(3)
param resourcePrefix string = 'datawiki'
@minLength(7)
param containerImageTag string
param modelDeployments array = []
param enablePublicNetworkAccess bool = environmentName != 'production'
param enableExternalIngress bool = environmentName == 'development'
param useSyntheticKnowledge bool = environmentName != 'production'
param deploySearch bool = environmentName == 'production'
param deployFoundry bool = environmentName == 'production'
param authoritativeRepositoryUrl string = ''
param mirrorRepositoryUrl string = ''
param repositoryProvider string = 'github'
param repositoryBranch string = 'main'
param repositoryPathFilter string = 'samples/wiki/**/*.md'
param githubTokenSecretName string = 'github-token'
param useKeyVaultForGithubToken bool = environmentName == 'production'
@secure()
param githubToken string = ''
param tags object = {
  application: 'datawiki-intelligence'
  environment: environmentName
  managedBy: 'bicep'
}

var suffix = toLower(uniqueString(subscription().id, resourceGroup().id, environmentName))
var baseName = '${resourcePrefix}-${environmentName}-${take(suffix, 6)}'
var storageName = take(replace('${resourcePrefix}${environmentName}${suffix}', '-', ''), 24)
var registryName = take(replace('${resourcePrefix}${environmentName}${suffix}', '-', ''), 50)
var keyVaultName = take(replace('${resourcePrefix}-${environmentName}-${suffix}', '-', ''), 24)
var containerRepository = 'datawiki-intelligence'
var useGithubCredential = useKeyVaultForGithubToken || !empty(githubToken)
var diagnostics = [
  {
    name: 'send-to-log-analytics'
    workspaceResourceId: logAnalytics.outputs.resourceId
  }
]

module identity 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  name: 'identity'
  params: {
    name: '${baseName}-identity'
    location: location
    tags: tags
  }
}

module logAnalytics 'br/public:avm/res/operational-insights/workspace:0.16.0' = {
  name: 'log-analytics'
  params: {
    name: '${baseName}-logs'
    location: location
    dataRetention: environmentName == 'production' ? 90 : 30
    dailyQuotaGb: environmentName == 'production' ? '5' : '1'
    tags: tags
  }
}

module appInsights 'br/public:avm/res/insights/component:0.8.0' = {
  name: 'application-insights'
  params: {
    name: '${baseName}-appi'
    location: location
    workspaceResourceId: logAnalytics.outputs.resourceId
    disableLocalAuth: true
    tags: tags
  }
}

module keyVault 'br/public:avm/res/key-vault/vault:0.14.0' = if (useKeyVaultForGithubToken) {
  name: 'key-vault'
  params: {
    name: keyVaultName
    location: location
    enableRbacAuthorization: true
    enablePurgeProtection: environmentName == 'production'
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    roleAssignments: [
      {
        principalId: identity.outputs.principalId
        principalType: 'ServicePrincipal'
        roleDefinitionIdOrName: 'Key Vault Secrets User'
      }
    ]
    diagnosticSettings: diagnostics
    tags: tags
  }
}

module registry 'br/public:avm/res/container-registry/registry:0.13.0' = {
  name: 'container-registry'
  params: {
    #disable-next-line BCP334
    name: registryName
    location: location
    acrAdminUserEnabled: false
    anonymousPullEnabled: false
    acrSku: environmentName == 'production' ? 'Premium' : 'Basic'
    exportPolicyStatus: 'disabled'
    networkRuleBypassAllowedForTasks: true
    networkRuleSetDefaultAction: environmentName == 'production' ? 'Deny' : 'Allow'
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    retentionPolicyDays: environmentName == 'production' ? 30 : 7
    retentionPolicyStatus: 'enabled'
    roleAssignments: [
      {
        principalId: identity.outputs.principalId
        principalType: 'ServicePrincipal'
        roleDefinitionIdOrName: 'AcrPull'
      }
    ]
    zoneRedundancy: environmentName == 'production' ? 'Enabled' : 'Disabled'
    diagnosticSettings: diagnostics
    tags: tags
  }
}

module storage 'br/public:avm/res/storage/storage-account:0.33.0' = {
  name: 'storage'
  params: {
    name: storageName
    location: location
    allowBlobPublicAccess: false
    allowCrossTenantReplication: false
    allowSharedKeyAccess: false
    defaultToOAuthAuthentication: true
    minimumTlsVersion: 'TLS1_2'
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    blobServices: {
      containers: [
        { name: 'downloads', publicAccess: 'None' }
        { name: 'dead-letter', publicAccess: 'None' }
      ]
      isVersioningEnabled: true
    }
    diagnosticSettings: diagnostics
    tags: tags
  }
}

module search 'br/public:avm/res/search/search-service:0.13.0' = if (deploySearch) {
  name: 'search'
  params: {
    name: '${baseName}-search'
    location: location
    disableLocalAuth: true
    dataExfiltrationProtections: ['All']
    managedIdentities: { systemAssigned: true }
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    semanticSearch: 'free'
    sku: environmentName == 'production' ? 'standard' : 'basic'
    replicaCount: environmentName == 'production' ? 3 : 1
    diagnosticSettings: diagnostics
    tags: tags
  }
}

module foundry 'br/public:avm/res/cognitive-services/account:0.19.0' = if (deployFoundry) {
  name: 'foundry'
  params: {
    name: '${baseName}-foundry'
    kind: 'AIServices'
    location: location
    allowProjectManagement: true
    customSubDomainName: '${baseName}-foundry'
    deployments: modelDeployments
    disableLocalAuth: true
    managedIdentities: { systemAssigned: true }
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    restrictOutboundNetworkAccess: environmentName == 'production'
    diagnosticSettings: diagnostics
    tags: tags
  }
}

module containerEnvironment 'br/public:avm/res/app/managed-environment:0.15.0' = {
  name: 'container-environment'
  params: {
    name: '${baseName}-cae'
    location: location
    appInsightsConnectionString: appInsights.outputs.connectionString
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsWorkspaceResourceId: logAnalytics.outputs.resourceId
    }
    publicNetworkAccess: enablePublicNetworkAccess ? 'Enabled' : 'Disabled'
    zoneRedundant: false
    tags: tags
  }
}

module api 'br/public:avm/res/app/container-app:0.23.0' = {
  name: 'api'
  params: {
    name: '${baseName}-api'
    location: location
    environmentResourceId: containerEnvironment.outputs.resourceId
    containers: [
      {
        name: 'api'
        image: '${registry.outputs.loginServer}/${containerRepository}:${containerImageTag}'
        resources: { cpu: json('0.5'), memory: '1Gi' }
        env: concat([
          { name: 'DATAWIKI_ENVIRONMENT', value: environmentName }
          { name: 'DATAWIKI_AUTH_MODE', value: 'entra' }
          { name: 'DATAWIKI_KNOWLEDGE_SOURCE_MODE', value: useSyntheticKnowledge ? 'synthetic' : 'repository' }
          { name: 'DATAWIKI_REPOSITORY_PROVIDER', value: repositoryProvider }
          { name: 'DATAWIKI_AUTHORITATIVE_REPOSITORY_URL', value: authoritativeRepositoryUrl }
          { name: 'DATAWIKI_MIRROR_REPOSITORY_URL', value: mirrorRepositoryUrl }
          { name: 'DATAWIKI_REPOSITORY_BRANCH', value: repositoryBranch }
          { name: 'DATAWIKI_REPOSITORY_PATH_FILTER', value: repositoryPathFilter }
          { name: 'DATAWIKI_KNOWLEDGE_INDEX_PATH', value: '/tmp/datawiki/knowledge-index.json' }
          { name: 'DATAWIKI_INGESTION_DEAD_LETTER_PATH', value: '/tmp/datawiki/ingestion-dead-letter.jsonl' }
          { name: 'DATAWIKI_SEARCH_ENDPOINT', value: deploySearch ? search!.outputs.endpoint : '' }
          { name: 'DATAWIKI_FOUNDRY_PROJECT_ENDPOINT', value: deployFoundry ? foundry!.outputs.endpoint : '' }
          { name: 'DATAWIKI_DOWNLOAD_STORAGE_ACCOUNT_URL', value: storage.outputs.primaryBlobEndpoint }
          { name: 'DATAWIKI_APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsights.outputs.connectionString }
        ], useGithubCredential ? [
          { name: 'DATAWIKI_GITHUB_TOKEN', secretRef: 'github-token' }
        ] : [])
        probes: [
          { type: 'Liveness', httpGet: { path: '/health', port: 8000 }, initialDelaySeconds: 10 }
          { type: 'Readiness', httpGet: { path: '/ready', port: 8000 }, initialDelaySeconds: 5 }
        ]
      }
    ]
    managedIdentities: { userAssignedResourceIds: [identity.outputs.resourceId] }
    secrets: !useGithubCredential ? [] : useKeyVaultForGithubToken ? [
      {
        name: 'github-token'
        keyVaultUrl: '${keyVault!.outputs.uri}secrets/${githubTokenSecretName}'
        identity: identity.outputs.resourceId
      }
    ] : [
      {
        name: 'github-token'
        value: githubToken
      }
    ]
    registries: [
      {
        server: registry.outputs.loginServer
        identity: identity.outputs.resourceId
      }
    ]
    ingressAllowInsecure: false
    ingressExternal: enableExternalIngress
    ingressTargetPort: 8000
    scaleSettings: {
      minReplicas: environmentName == 'production' ? 2 : 1
      maxReplicas: environmentName == 'production' ? 10 : 3
    }
    diagnosticSettings: diagnostics
    tags: tags
  }
}

output apiFqdn string = api.outputs.fqdn
output containerImage string = '${registry.outputs.loginServer}/${containerRepository}:${containerImageTag}'
output containerRegistryName string = registry.outputs.name
output containerRegistryLoginServer string = registry.outputs.loginServer
output identityPrincipalId string = identity.outputs.principalId
output keyVaultName string = useKeyVaultForGithubToken ? keyVault!.outputs.name : ''
output searchEndpoint string = deploySearch ? search!.outputs.endpoint : ''
output foundryEndpoint string = deployFoundry ? foundry!.outputs.endpoint : ''
output storageEndpoint string = storage.outputs.primaryBlobEndpoint
