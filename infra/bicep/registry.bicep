targetScope = 'resourceGroup'

@allowed(['development', 'test', 'production'])
param environmentName string
param location string = resourceGroup().location
@minLength(3)
param resourcePrefix string = 'datawiki'
param bootstrapPrincipalId string = ''
param deployKeyVault bool = environmentName == 'production'
param tags object = {
  application: 'datawiki-intelligence'
  environment: environmentName
  managedBy: 'bicep'
}

var suffix = toLower(uniqueString(subscription().id, resourceGroup().id, environmentName))
var registryName = take(replace('${resourcePrefix}${environmentName}${suffix}', '-', ''), 50)
var keyVaultName = take(replace('${resourcePrefix}-${environmentName}-${suffix}', '-', ''), 24)

module registry 'br/public:avm/res/container-registry/registry:0.13.0' = {
  name: 'container-registry-bootstrap'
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
    publicNetworkAccess: environmentName == 'production' ? 'Disabled' : 'Enabled'
    retentionPolicyDays: environmentName == 'production' ? 30 : 7
    retentionPolicyStatus: 'enabled'
    zoneRedundancy: environmentName == 'production' ? 'Enabled' : 'Disabled'
    tags: tags
  }
}

module keyVault 'br/public:avm/res/key-vault/vault:0.14.0' = if (deployKeyVault) {
  name: 'key-vault-bootstrap'
  params: {
    name: keyVaultName
    location: location
    enableRbacAuthorization: true
    enablePurgeProtection: environmentName == 'production'
    publicNetworkAccess: environmentName == 'production' ? 'Disabled' : 'Enabled'
    roleAssignments: empty(bootstrapPrincipalId) ? [] : [
      {
        principalId: bootstrapPrincipalId
        principalType: 'User'
        roleDefinitionIdOrName: 'Key Vault Secrets Officer'
      }
    ]
    tags: tags
  }
}

output registryName string = registry.outputs.name
output registryLoginServer string = registry.outputs.loginServer
output keyVaultName string = deployKeyVault ? keyVault!.outputs.name : ''
