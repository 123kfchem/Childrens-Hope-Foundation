from typing import Any
from django.db import models

class Donation(models.Model):
    objects: models.Manager[Any]
    ...

class Notification(models.Model):
    objects: models.Manager[Any]
    ...

class TransparencyReport(models.Model):
    objects: models.Manager[Any]
    ...
