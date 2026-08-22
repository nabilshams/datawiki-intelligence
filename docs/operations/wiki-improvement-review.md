# Wiki improvement review

Model-generated content is never written to the curated wiki or indexed as authoritative content.
Proposed corrections are captured as a GitHub or Bitbucket issue or pull request in the configured
authoritative repository and must include the affected path, section, observed evidence, proposed
wording, classification, and domain owner.

At least one designated wiki owner and, for metric definitions, one semantic-model owner must
approve the change. Normal repository branch protection, CODEOWNERS, secret scanning, and content
classification checks apply. The approved merge commit becomes authoritative only after the next
successful ingestion report identifies that exact commit.
