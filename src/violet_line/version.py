"""Version markers for the Violet Line package.

The package version tracks the code surface; the registry digest (see
``violet_line.serialization.registry_digest``) tracks the consent-rule
content. Reviewers can pin both when citing an assessment.
"""

__version__ = "0.5.0"

# Native contract revisions are independent of package publication metadata.
ASSESSMENT_SCHEMA = "violet.assessment/3.0"
EVALUATOR_VERSION = "violet.evaluator/3.0"
