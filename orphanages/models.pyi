from typing import Any
from django.db import models

class Orphanage(models.Model):
    objects: models.Manager[Any]
    ...

class Need(models.Model):
    # Expose the Django manager so type checkers recognize `.objects`
    objects: models.Manager[Any]
    ...
