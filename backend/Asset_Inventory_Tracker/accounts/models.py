from django.db import models


class Employee(models.Model):
	STATUS_ACTIVE = "active"
	STATUS_INACTIVE = "inactive"
	STATUS_CHOICES = [
		(STATUS_ACTIVE, "Active"),
		(STATUS_INACTIVE, "Inactive"),
	]

	employee_code = models.CharField(max_length=30, unique=True)
	first_name = models.CharField(max_length=120)
	last_name = models.CharField(max_length=120)
	email = models.EmailField(unique=True)
	department = models.CharField(max_length=120)
	job_title = models.CharField(max_length=120, blank=True)
	phone = models.CharField(max_length=30, blank=True)
	location = models.ForeignKey(
		"core.Location",
		null=True,
		blank=True,
		on_delete=models.SET_NULL,
		related_name="employees",
	)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["first_name", "last_name"]

	@property
	def full_name(self) -> str:
		return f"{self.first_name} {self.last_name}".strip()

	def __str__(self) -> str:
		return f"{self.employee_code} - {self.full_name}"
