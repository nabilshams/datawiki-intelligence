targetScope = 'resourceGroup'

param location string = resourceGroup().location
param resourcePrefix string = 'datawiki'
param projectName string = 'datawiki-intelligence-test'
param operatorPrincipalId string
param logAnalyticsWorkspaceName string = 'datawiki-test-zbeenh-logs'
param tags object = {
  application: 'datawiki-intelligence'
  environment: 'test'
  managedBy: 'bicep'
  workload: 'foundry-iq'
}

var suffix = toLower(uniqueString(subscription().id, resourceGroup().id, projectName))
var foundryName = '${resourcePrefix}-iq-${take(suffix, 8)}'
var searchName = '${resourcePrefix}-iq-${take(suffix, 8)}-search'

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2025-07-01' existing = {
  name: logAnalyticsWorkspaceName
}

var diagnostics = [
  {
    name: 'send-to-log-analytics'
    workspaceResourceId: logAnalytics.id
  }
]

module foundry 'br/public:avm/res/cognitive-services/account:0.19.0' = {
  name: 'foundry-iq-account'
  params: {
    name: foundryName
    kind: 'AIServices'
    location: location
    allowProjectManagement: true
    customSubDomainName: foundryName
    disableLocalAuth: true
    managedIdentities: { systemAssigned: true }
    publicNetworkAccess: 'Enabled'
    restrictOutboundNetworkAccess: false
    diagnosticSettings: diagnostics
    tags: tags
  }
}

resource foundryAccount 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = {
  name: foundryName
}

resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: foundryAccount
  name: projectName
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    displayName: 'DataWiki Intelligence Test'
    description: 'Test project for the one-time Foundry IQ wiki snapshot.'
  }
  tags: tags
  dependsOn: [foundry]
}

module search 'br/public:avm/res/search/search-service:0.13.0' = {
  name: 'foundry-iq-search'
  params: {
    name: searchName
    location: location
    disableLocalAuth: true
    managedIdentities: { systemAssigned: true }
    publicNetworkAccess: 'Enabled'
    semanticSearch: 'free'
    sku: 'basic'
    replicaCount: 1
    roleAssignments: [
      {
        principalId: operatorPrincipalId
        principalType: 'User'
        roleDefinitionIdOrName: 'Search Service Contributor'
      }
      {
        principalId: operatorPrincipalId
        principalType: 'User'
        roleDefinitionIdOrName: 'Search Index Data Contributor'
      }
      {
        principalId: operatorPrincipalId
        principalType: 'User'
        roleDefinitionIdOrName: 'Search Index Data Reader'
      }
      {
        principalId: project.identity.principalId
        principalType: 'ServicePrincipal'
        roleDefinitionIdOrName: 'Search Index Data Reader'
      }
    ]
    diagnosticSettings: diagnostics
    tags: tags
  }
}

output foundryAccountName string = foundry.outputs.name
output foundryAccountResourceId string = foundry.outputs.resourceId
output foundryEndpoint string = foundry.outputs.endpoint
output projectEndpoint string = 'https://${foundryName}.services.ai.azure.com/api/projects/${projectName}'
output projectName string = project.name
output projectPrincipalId string = project.identity.principalId
output projectResourceId string = project.id
output searchEndpoint string = search.outputs.endpoint
output searchName string = search.outputs.name
output searchResourceId string = search.outputs.resourceId
