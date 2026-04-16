from django.db import models


class TimeStampedModel(models.Model):
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		abstract = True


class Category(TimeStampedModel):
	name = models.CharField(max_length=120, unique=True)
	description = models.TextField(blank=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name


class Location(TimeStampedModel):
	name = models.CharField(max_length=120)
	building = models.CharField(max_length=120, blank=True)
	floor = models.CharField(max_length=50, blank=True)
	room = models.CharField(max_length=50, blank=True)
	address = models.TextField(blank=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name
