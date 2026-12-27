"""The agent does not start without its scanner, so the tests give it a name."""

import os

os.environ.setdefault(
    "MODEL_ARMOR_TEMPLATE",
    "projects/test-project/locations/europe-west1/templates/test-template",
)
