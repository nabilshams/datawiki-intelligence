using '../main.bicep'

param environmentName = 'test'
param containerImageTag = 'REQUIRED_IMMUTABLE_TEST_TAG'
param enableExternalIngress = false
param useSyntheticKnowledge = false
param deploySearch = false
param deployFoundry = false
param repositoryProvider = 'github'
param authoritativeRepositoryUrl = 'https://github.com/nabilshams/datawiki-intelligence'
param repositoryBranch = 'main'
param repositoryPathFilter = 'samples/wiki/**/*.md'
param useKeyVaultForGithubToken = false
param modelDeployments = []
