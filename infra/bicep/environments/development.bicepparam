using '../main.bicep'

param environmentName = 'development'
param containerImageTag = 'REQUIRED_IMMUTABLE_DEVELOPMENT_TAG'
param modelDeployments = []
