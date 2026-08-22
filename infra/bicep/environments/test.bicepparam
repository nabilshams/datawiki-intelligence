using '../main.bicep'

param environmentName = 'test'
param containerImageTag = 'REQUIRED_IMMUTABLE_TEST_TAG'
param enableExternalIngress = false
param useSyntheticKnowledge = true
param deploySearch = false
param deployFoundry = false
param modelDeployments = []
