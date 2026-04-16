from django.db import models


class SoftwareLicense(models.Model):
	STATUS_ACTIVE = "active"
	STATUS_EXPIRING_SOON = "expiring_soon"
	STATUS_EXPIRED = "expired"
	STATUS_CANCELLED = "cancelled"
	STATUS_CHOICES = [
		(STATUS_ACTIVE, "Active"),
		(STATUS_EXPIRING_SOON, "Expiring Soon"),
		(STATUS_EXPIRED, "Expired"),
		(STATUS_CANCELLED, "Cancelled"),
	]

	software_name = models.CharField(max_length=150)
	vendor = models.CharField(max_length=120)
	license_key = models.CharField(max_length=255, blank=True)
	license_type = models.CharField(max_length=80, blank=True)
	seats_total = models.PositiveIntegerField(default=1)
	seats_used = models.PositiveIntegerField(default=0)
	purchase_date = models.DateField(null=True, blank=True)
	expiry_date = models.DateField(null=True, blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["software_name", "vendor"]

	def __str__(self) -> str:
		return f"{self.software_name} ({self.vendor})"
