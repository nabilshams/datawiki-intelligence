using '../main.bicep'

param environmentName = 'production'
param containerImageTag = 'REQUIRED_IMMUTABLE_PRODUCTION_TAG'
param enablePublicNetworkAccess = false
param modelDeployments = []
