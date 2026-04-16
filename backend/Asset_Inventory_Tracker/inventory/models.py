from django.db import models


class Asset(models.Model):
	STATUS_AVAILABLE = "available"
	STATUS_ASSIGNED = "assigned"
	STATUS_MAINTENANCE = "maintenance"
	STATUS_RETIRED = "retired"
	STATUS_LOST = "lost"
	STATUS_CHOICES = [
		(STATUS_AVAILABLE, "Available"),
		(STATUS_ASSIGNED, "Assigned"),
		(STATUS_MAINTENANCE, "Maintenance"),
		(STATUS_RETIRED, "Retired"),
		(STATUS_LOST, "Lost"),
	]

	asset_tag = models.CharField(max_length=50, unique=True)
	name = models.CharField(max_length=200)
	serial_number = models.CharField(max_length=100, unique=True)
	category = models.ForeignKey(
		"core.Category",
		null=True,
		blank=True,
		on_delete=models.SET_NULL,
		related_name="assets",
	)
	brand = models.CharField(max_length=120, blank=True)
	model = models.CharField(max_length=120, blank=True)
	purchase_date = models.DateField(null=True, blank=True)
	purchase_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
	warranty_expiry = models.DateField(null=True, blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
	condition = models.CharField(max_length=80, blank=True)
	location = models.ForeignKey(
		"core.Location",
		null=True,
		blank=True,
		on_delete=models.SET_NULL,
		related_name="assets",
	)
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["asset_tag"]

	def __str__(self) -> str:
		return f"{self.asset_tag} - {self.name}"
