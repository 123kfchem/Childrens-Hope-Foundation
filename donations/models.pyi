from typing import Any
from django.db import models

class Donation(models.Model):
    objects: models.Manager
    ...

class Notification(models.Model):
    objects: models.Manager
    ...

class TransparencyReport(models.Model):
    objects: models.Manager
    ...
