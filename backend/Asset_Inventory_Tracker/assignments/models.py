from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Assignment(models.Model):
	STATUS_ACTIVE = "active"
	STATUS_RETURNED = "returned"
	STATUS_CHOICES = [
		(STATUS_ACTIVE, "Active"),
		(STATUS_RETURNED, "Returned"),
	]

	user = models.ForeignKey("accounts.Employee", on_delete=models.PROTECT, related_name="assignments")
	asset = models.ForeignKey("inventory.Asset", on_delete=models.PROTECT, related_name="assignments")
	checkout_date = models.DateField(default=timezone.now)
	expected_return_date = models.DateField(null=True, blank=True)
	return_date = models.DateField(null=True, blank=True)
	assigned_by = models.CharField(max_length=120, blank=True)
	notes = models.TextField(blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-checkout_date", "-created_at"]

	def clean(self):
		if self.return_date and self.return_date < self.checkout_date:
			raise ValidationError("Return date cannot be before checkout date.")

		if self.return_date is None:
			already_assigned = Assignment.objects.filter(asset=self.asset, return_date__isnull=True)
			if self.pk:
				already_assigned = already_assigned.exclude(pk=self.pk)
			if already_assigned.exists():
				raise ValidationError("This asset already has an active assignment.")

	def save(self, *args, **kwargs):
		self.full_clean()
		super().save(*args, **kwargs)

	def __str__(self) -> str:
		return f"{self.asset.asset_tag} -> {self.user.employee_code}"
