from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

from accounts.models import Employee
from assignments.models import Assignment
from core.models import Category, Location
from inventory.models import Asset
from licenses.models import SoftwareLicense


api = FastAPI(title="Professional Asset & Inventory Tracker API", version="1.0.0")

api.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EmployeeCreate(BaseModel):
    employee_code: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    job_title: Optional[str] = ""
    phone: Optional[str] = ""
    location_id: Optional[int] = None
    status: str = Employee.STATUS_ACTIVE


class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    job_title: Optional[str] = None
    phone: Optional[str] = None
    location_id: Optional[int] = None
    status: Optional[str] = None


class CategoryPayload(BaseModel):
    name: str
    description: Optional[str] = ""


class LocationPayload(BaseModel):
    name: str
    building: Optional[str] = ""
    floor: Optional[str] = ""
    room: Optional[str] = ""
    address: Optional[str] = ""


class AssetCreate(BaseModel):
    asset_tag: str
    name: str
    serial_number: str
    category_id: Optional[int] = None
    brand: Optional[str] = ""
    model: Optional[str] = ""
    purchase_date: Optional[date] = None
    purchase_cost: Optional[Decimal] = Field(default=None, ge=0)
    warranty_expiry: Optional[date] = None
    status: str = Asset.STATUS_AVAILABLE
    condition: Optional[str] = ""
    location_id: Optional[int] = None
    notes: Optional[str] = ""


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    purchase_date: Optional[date] = None
    purchase_cost: Optional[Decimal] = Field(default=None, ge=0)
    warranty_expiry: Optional[date] = None
    status: Optional[str] = None
    condition: Optional[str] = None
    location_id: Optional[int] = None
    notes: Optional[str] = None


class AssignmentCreate(BaseModel):
    user_id: int
    asset_id: int
    checkout_date: date = Field(default_factory=date.today)
    expected_return_date: Optional[date] = None
    assigned_by: Optional[str] = ""
    notes: Optional[str] = ""


class AssignmentReturn(BaseModel):
    return_date: date = Field(default_factory=date.today)


class LicenseCreate(BaseModel):
    software_name: str
    vendor: str
    license_key: Optional[str] = ""
    license_type: Optional[str] = ""
    seats_total: int = Field(default=1, ge=1)
    seats_used: int = Field(default=0, ge=0)
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    notes: Optional[str] = ""


class LicenseUpdate(BaseModel):
    software_name: Optional[str] = None
    vendor: Optional[str] = None
    license_key: Optional[str] = None
    license_type: Optional[str] = None
    seats_total: Optional[int] = Field(default=None, ge=1)
    seats_used: Optional[int] = Field(default=None, ge=0)
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: Optional[str] = None
    notes: Optional[str] = None


def success_response(message: str, data):
    return {"success": True, "message": message, "data": data}


def error_response(message: str, errors: Optional[dict] = None):
    payload = {"success": False, "message": message}
    if errors:
        payload["errors"] = errors
    return payload


def _license_status(expiry_date: Optional[date]) -> str:
    if not expiry_date:
        return SoftwareLicense.STATUS_ACTIVE

    today = date.today()
    if expiry_date < today:
        return SoftwareLicense.STATUS_EXPIRED
    if expiry_date <= today + timedelta(days=30):
        return SoftwareLicense.STATUS_EXPIRING_SOON
    return SoftwareLicense.STATUS_ACTIVE


def _employee_to_dict(employee: Employee) -> dict:
    return {
        "id": employee.id,
        "employee_code": employee.employee_code,
        "first_name": employee.first_name,
        "last_name": employee.last_name,
        "full_name": employee.full_name,
        "email": employee.email,
        "department": employee.department,
        "job_title": employee.job_title,
        "phone": employee.phone,
        "location_id": employee.location_id,
        "location_name": employee.location.name if employee.location else None,
        "status": employee.status,
        "created_at": employee.created_at,
        "updated_at": employee.updated_at,
    }


def _asset_to_dict(asset: Asset) -> dict:
    active_assignment = asset.assignments.filter(return_date__isnull=True).select_related("user").first()
    return {
        "id": asset.id,
        "asset_tag": asset.asset_tag,
        "name": asset.name,
        "serial_number": asset.serial_number,
        "category_id": asset.category_id,
        "category_name": asset.category.name if asset.category else None,
        "brand": asset.brand,
        "model": asset.model,
        "purchase_date": asset.purchase_date,
        "purchase_cost": str(asset.purchase_cost) if asset.purchase_cost is not None else None,
        "warranty_expiry": asset.warranty_expiry,
        "status": asset.status,
        "condition": asset.condition,
        "location_id": asset.location_id,
        "location_name": asset.location.name if asset.location else None,
        "assigned_to": active_assignment.user.full_name if active_assignment else None,
        "assigned_to_id": active_assignment.user_id if active_assignment else None,
        "notes": asset.notes,
        "created_at": asset.created_at,
        "updated_at": asset.updated_at,
    }


def _assignment_to_dict(assignment: Assignment) -> dict:
    return {
        "id": assignment.id,
        "user_id": assignment.user_id,
        "user_name": assignment.user.full_name,
        "asset_id": assignment.asset_id,
        "asset_tag": assignment.asset.asset_tag,
        "asset_name": assignment.asset.name,
        "checkout_date": assignment.checkout_date,
        "expected_return_date": assignment.expected_return_date,
        "return_date": assignment.return_date,
        "assigned_by": assignment.assigned_by,
        "notes": assignment.notes,
        "status": assignment.status,
        "created_at": assignment.created_at,
        "updated_at": assignment.updated_at,
    }


def _license_to_dict(license_obj: SoftwareLicense) -> dict:
    masked_key = ""
    if license_obj.license_key:
        masked_key = f"****{license_obj.license_key[-4:]}" if len(license_obj.license_key) > 4 else "****"

    return {
        "id": license_obj.id,
        "software_name": license_obj.software_name,
        "vendor": license_obj.vendor,
        "license_key_masked": masked_key,
        "license_type": license_obj.license_type,
        "seats_total": license_obj.seats_total,
        "seats_used": license_obj.seats_used,
        "purchase_date": license_obj.purchase_date,
        "expiry_date": license_obj.expiry_date,
        "status": license_obj.status,
        "notes": license_obj.notes,
        "created_at": license_obj.created_at,
        "updated_at": license_obj.updated_at,
    }


@api.get("/health")
def health_check():
    return success_response("API is healthy", {"service": "asset-inventory-tracker"})


@api.get("/")
@api.get("")
def api_root():
    return success_response(
        "Asset Inventory Tracker API",
        {
            "health": "/api/v1/health",
            "users": "/api/v1/users",
            "assets": "/api/v1/assets",
            "assignments": "/api/v1/assignments",
            "licenses": "/api/v1/licenses",
            "dashboard": "/api/v1/dashboard/summary",
        },
    )


@api.get("/users")
def list_users(search: str = ""):
    qs = Employee.objects.select_related("location").all()
    if search:
        qs = qs.filter(
            Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(email__icontains=search)
            | Q(employee_code__icontains=search)
            | Q(department__icontains=search)
        )
    data = [_employee_to_dict(user) for user in qs]
    return success_response("Users fetched", data)


@api.get("/users/{user_id}")
def get_user(user_id: int):
    user = Employee.objects.select_related("location").filter(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=error_response("User not found"))
    return success_response("User fetched", _employee_to_dict(user))


@api.post("/users")
def create_user(payload: EmployeeCreate):
    location = None
    if payload.location_id:
        location = Location.objects.filter(id=payload.location_id).first()
        if not location:
            raise HTTPException(status_code=400, detail=error_response("Invalid location_id"))

    try:
        user = Employee.objects.create(
            employee_code=payload.employee_code,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            department=payload.department,
            job_title=payload.job_title or "",
            phone=payload.phone or "",
            location=location,
            status=payload.status,
        )
    except IntegrityError:
        raise HTTPException(status_code=400, detail=error_response("Employee code or email already exists"))

    return success_response("User created successfully", _employee_to_dict(user))


@api.put("/users/{user_id}")
def update_user(user_id: int, payload: EmployeeUpdate):
    user = Employee.objects.filter(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=error_response("User not found"))

    updates = payload.model_dump(exclude_unset=True)
    if "location_id" in updates:
        location_id = updates.pop("location_id")
        if location_id is None:
            user.location = None
        else:
            location = Location.objects.filter(id=location_id).first()
            if not location:
                raise HTTPException(status_code=400, detail=error_response("Invalid location_id"))
            user.location = location

    for key, value in updates.items():
        setattr(user, key, value)

    try:
        user.save()
    except IntegrityError:
        raise HTTPException(status_code=400, detail=error_response("Employee code or email already exists"))

    return success_response("User updated successfully", _employee_to_dict(user))


@api.delete("/users/{user_id}")
def deactivate_user(user_id: int):
    user = Employee.objects.filter(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=error_response("User not found"))

    active_assets_count = Assignment.objects.filter(user_id=user.id, return_date__isnull=True).count()
    if active_assets_count > 0:
        raise HTTPException(
            status_code=400,
            detail=error_response("Cannot deactivate user with active assigned assets"),
        )

    user.status = Employee.STATUS_INACTIVE
    user.save(update_fields=["status", "updated_at"])
    return success_response("User deactivated successfully", _employee_to_dict(user))


@api.get("/users/{user_id}/assets")
def user_assets(user_id: int):
    user = Employee.objects.filter(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=error_response("User not found"))

    assignments = Assignment.objects.filter(user_id=user.id, return_date__isnull=True).select_related("asset")
    data = [_asset_to_dict(a.asset) for a in assignments]
    return success_response("User assets fetched", data)


@api.get("/users/{user_id}/assignments")
def user_assignments(user_id: int):
    user = Employee.objects.filter(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=error_response("User not found"))

    assignments = Assignment.objects.filter(user_id=user.id).select_related("user", "asset")
    data = [_assignment_to_dict(item) for item in assignments]
    return success_response("User assignments fetched", data)


@api.get("/categories")
def list_categories():
    data = [{"id": c.id, "name": c.name, "description": c.description} for c in Category.objects.all()]
    return success_response("Categories fetched", data)


@api.post("/categories")
def create_category(payload: CategoryPayload):
    try:
        category = Category.objects.create(name=payload.name, description=payload.description or "")
    except IntegrityError:
        raise HTTPException(status_code=400, detail=error_response("Category name must be unique"))
    return success_response(
        "Category created successfully",
        {"id": category.id, "name": category.name, "description": category.description},
    )


@api.get("/locations")
def list_locations():
    data = [
        {
            "id": loc.id,
            "name": loc.name,
            "building": loc.building,
            "floor": loc.floor,
            "room": loc.room,
            "address": loc.address,
        }
        for loc in Location.objects.all()
    ]
    return success_response("Locations fetched", data)


@api.post("/locations")
def create_location(payload: LocationPayload):
    location = Location.objects.create(
        name=payload.name,
        building=payload.building or "",
        floor=payload.floor or "",
        room=payload.room or "",
        address=payload.address or "",
    )
    return success_response(
        "Location created successfully",
        {
            "id": location.id,
            "name": location.name,
            "building": location.building,
            "floor": location.floor,
            "room": location.room,
            "address": location.address,
        },
    )


@api.get("/assets")
def list_assets(
    search: str = "",
    status: Optional[str] = None,
    category_id: Optional[int] = None,
    location_id: Optional[int] = None,
    assigned: Optional[bool] = None,
):
    qs = Asset.objects.select_related("category", "location").all()

    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(serial_number__icontains=search)
            | Q(asset_tag__icontains=search)
            | Q(category__name__icontains=search)
            | Q(location__name__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if category_id:
        qs = qs.filter(category_id=category_id)
    if location_id:
        qs = qs.filter(location_id=location_id)
    if assigned is True:
        qs = qs.filter(assignments__return_date__isnull=True).distinct()
    if assigned is False:
        qs = qs.exclude(assignments__return_date__isnull=True)

    data = [_asset_to_dict(asset) for asset in qs]
    return success_response("Assets fetched", data)


@api.get("/assets/{asset_id}")
def get_asset(asset_id: int):
    asset = Asset.objects.select_related("category", "location").filter(id=asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail=error_response("Asset not found"))
    return success_response("Asset fetched", _asset_to_dict(asset))


@api.post("/assets")
def create_asset(payload: AssetCreate):
    category = None
    location = None

    if payload.category_id:
        category = Category.objects.filter(id=payload.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail=error_response("Invalid category_id"))

    if payload.location_id:
        location = Location.objects.filter(id=payload.location_id).first()
        if not location:
            raise HTTPException(status_code=400, detail=error_response("Invalid location_id"))

    try:
        asset = Asset.objects.create(
            asset_tag=payload.asset_tag,
            name=payload.name,
            serial_number=payload.serial_number,
            category=category,
            brand=payload.brand or "",
            model=payload.model or "",
            purchase_date=payload.purchase_date,
            purchase_cost=payload.purchase_cost,
            warranty_expiry=payload.warranty_expiry,
            status=payload.status,
            condition=payload.condition or "",
            location=location,
            notes=payload.notes or "",
        )
    except IntegrityError:
        raise HTTPException(status_code=400, detail=error_response("Asset tag or serial number already exists"))

    return success_response("Asset created successfully", _asset_to_dict(asset))


@api.put("/assets/{asset_id}")
def update_asset(asset_id: int, payload: AssetUpdate):
    asset = Asset.objects.filter(id=asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail=error_response("Asset not found"))

    updates = payload.model_dump(exclude_unset=True)

    if "category_id" in updates:
        category_id = updates.pop("category_id")
        if category_id is None:
            asset.category = None
        else:
            category = Category.objects.filter(id=category_id).first()
            if not category:
                raise HTTPException(status_code=400, detail=error_response("Invalid category_id"))
            asset.category = category

    if "location_id" in updates:
        location_id = updates.pop("location_id")
        if location_id is None:
            asset.location = None
        else:
            location = Location.objects.filter(id=location_id).first()
            if not location:
                raise HTTPException(status_code=400, detail=error_response("Invalid location_id"))
            asset.location = location

    for key, value in updates.items():
        setattr(asset, key, value)

    try:
        asset.save()
    except IntegrityError:
        raise HTTPException(status_code=400, detail=error_response("Asset tag or serial number already exists"))

    return success_response("Asset updated successfully", _asset_to_dict(asset))


@api.patch("/assets/{asset_id}/status")
def change_asset_status(asset_id: int, status: str = Query(...)):
    asset = Asset.objects.filter(id=asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail=error_response("Asset not found"))

    active_assignment_exists = Assignment.objects.filter(asset_id=asset.id, return_date__isnull=True).exists()
    if status in [Asset.STATUS_MAINTENANCE, Asset.STATUS_RETIRED, Asset.STATUS_LOST] and active_assignment_exists:
        raise HTTPException(
            status_code=400,
            detail=error_response("Cannot change to this status while asset is actively assigned"),
        )

    asset.status = status
    asset.save(update_fields=["status", "updated_at"])
    return success_response("Asset status updated", _asset_to_dict(asset))


@api.delete("/assets/{asset_id}")
def retire_asset(asset_id: int):
    asset = Asset.objects.filter(id=asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail=error_response("Asset not found"))

    active_assignment_exists = Assignment.objects.filter(asset_id=asset.id, return_date__isnull=True).exists()
    if active_assignment_exists:
        raise HTTPException(status_code=400, detail=error_response("Cannot retire actively assigned asset"))

    asset.status = Asset.STATUS_RETIRED
    asset.save(update_fields=["status", "updated_at"])
    return success_response("Asset retired successfully", _asset_to_dict(asset))


@api.get("/assets/{asset_id}/assignments")
def asset_assignments(asset_id: int):
    asset = Asset.objects.filter(id=asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail=error_response("Asset not found"))

    assignments = Assignment.objects.filter(asset_id=asset.id).select_related("user", "asset")
    data = [_assignment_to_dict(item) for item in assignments]
    return success_response("Asset assignments fetched", data)


@api.get("/assignments")
def list_assignments(active_only: bool = False):
    qs = Assignment.objects.select_related("user", "asset")
    if active_only:
        qs = qs.filter(return_date__isnull=True)

    data = [_assignment_to_dict(item) for item in qs]
    return success_response("Assignments fetched", data)


@api.get("/assignments/{assignment_id}")
def get_assignment(assignment_id: int):
    assignment = Assignment.objects.select_related("user", "asset").filter(id=assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail=error_response("Assignment not found"))
    return success_response("Assignment fetched", _assignment_to_dict(assignment))


@api.post("/assignments")
def create_assignment(payload: AssignmentCreate):
    with transaction.atomic():
        user = Employee.objects.filter(id=payload.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=error_response("User not found"))
        if user.status != Employee.STATUS_ACTIVE:
            raise HTTPException(status_code=400, detail=error_response("Cannot assign asset to inactive user"))

        asset = Asset.objects.select_for_update().filter(id=payload.asset_id).first()
        if not asset:
            raise HTTPException(status_code=404, detail=error_response("Asset not found"))
        if asset.status != Asset.STATUS_AVAILABLE:
            raise HTTPException(status_code=400, detail=error_response("Only available assets can be assigned"))

        active_assignment_exists = Assignment.objects.filter(asset_id=asset.id, return_date__isnull=True).exists()
        if active_assignment_exists:
            raise HTTPException(status_code=400, detail=error_response("Asset is already assigned"))

        assignment = Assignment.objects.create(
            user=user,
            asset=asset,
            checkout_date=payload.checkout_date,
            expected_return_date=payload.expected_return_date,
            assigned_by=payload.assigned_by or "",
            notes=payload.notes or "",
            status=Assignment.STATUS_ACTIVE,
        )
        asset.status = Asset.STATUS_ASSIGNED
        asset.save(update_fields=["status", "updated_at"])

    return success_response("Asset assigned successfully", _assignment_to_dict(assignment))


@api.patch("/assignments/{assignment_id}/return")
def return_assignment(assignment_id: int, payload: AssignmentReturn):
    with transaction.atomic():
        assignment = Assignment.objects.select_related("asset", "user").select_for_update().filter(id=assignment_id).first()
        if not assignment:
            raise HTTPException(status_code=404, detail=error_response("Assignment not found"))
        if assignment.return_date is not None:
            raise HTTPException(status_code=400, detail=error_response("Assignment already returned"))
        if payload.return_date < assignment.checkout_date:
            raise HTTPException(status_code=400, detail=error_response("Return date cannot be before checkout date"))

        assignment.return_date = payload.return_date
        assignment.status = Assignment.STATUS_RETURNED
        assignment.save(update_fields=["return_date", "status", "updated_at"])

        assignment.asset.status = Asset.STATUS_AVAILABLE
        assignment.asset.save(update_fields=["status", "updated_at"])

    return success_response("Asset returned successfully", _assignment_to_dict(assignment))


@api.get("/licenses")
def list_licenses():
    data = [_license_to_dict(item) for item in SoftwareLicense.objects.all()]
    return success_response("Licenses fetched", data)


@api.get("/licenses/{license_id}")
def get_license(license_id: int):
    item = SoftwareLicense.objects.filter(id=license_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=error_response("License not found"))
    return success_response("License fetched", _license_to_dict(item))


@api.post("/licenses")
def create_license(payload: LicenseCreate):
    if payload.seats_used > payload.seats_total:
        raise HTTPException(status_code=400, detail=error_response("seats_used cannot be greater than seats_total"))

    status = _license_status(payload.expiry_date)
    item = SoftwareLicense.objects.create(
        software_name=payload.software_name,
        vendor=payload.vendor,
        license_key=payload.license_key or "",
        license_type=payload.license_type or "",
        seats_total=payload.seats_total,
        seats_used=payload.seats_used,
        purchase_date=payload.purchase_date,
        expiry_date=payload.expiry_date,
        status=status,
        notes=payload.notes or "",
    )
    return success_response("License created successfully", _license_to_dict(item))


@api.put("/licenses/{license_id}")
def update_license(license_id: int, payload: LicenseUpdate):
    item = SoftwareLicense.objects.filter(id=license_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=error_response("License not found"))

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(item, key, value)

    if item.seats_used > item.seats_total:
        raise HTTPException(status_code=400, detail=error_response("seats_used cannot be greater than seats_total"))

    if "status" not in updates:
        item.status = _license_status(item.expiry_date)

    item.save()
    return success_response("License updated successfully", _license_to_dict(item))


@api.delete("/licenses/{license_id}")
def archive_license(license_id: int):
    item = SoftwareLicense.objects.filter(id=license_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=error_response("License not found"))

    item.status = SoftwareLicense.STATUS_CANCELLED
    item.save(update_fields=["status", "updated_at"])
    return success_response("License archived successfully", _license_to_dict(item))


@api.get("/licenses/expiring")
def expiring_licenses(days: int = 30):
    limit_date = date.today() + timedelta(days=days)
    qs = SoftwareLicense.objects.filter(expiry_date__isnull=False, expiry_date__lte=limit_date).exclude(
        status=SoftwareLicense.STATUS_CANCELLED
    )
    data = [_license_to_dict(item) for item in qs]
    return success_response("Expiring licenses fetched", data)


@api.get("/dashboard/summary")
def dashboard_summary():
    total_assets = Asset.objects.count()
    assigned_assets = Asset.objects.filter(status=Asset.STATUS_ASSIGNED).count()
    available_assets = Asset.objects.filter(status=Asset.STATUS_AVAILABLE).count()
    maintenance_assets = Asset.objects.filter(status=Asset.STATUS_MAINTENANCE).count()
    retired_assets = Asset.objects.filter(status=Asset.STATUS_RETIRED).count()

    expiring_licenses_30_days = SoftwareLicense.objects.filter(
        expiry_date__isnull=False,
        expiry_date__gte=date.today(),
        expiry_date__lte=date.today() + timedelta(days=30),
    ).count()

    recent_assignments_qs = Assignment.objects.select_related("user", "asset").order_by("-created_at")[:8]
    recent_assignments = [_assignment_to_dict(item) for item in recent_assignments_qs]

    assets_by_category = [
        {"name": row["category__name"] or "Uncategorized", "value": row["count"]}
        for row in Asset.objects.values("category__name").annotate(count=Count("id")).order_by("-count")
    ]

    assets_by_location = [
        {"name": row["location__name"] or "Unassigned", "value": row["count"]}
        for row in Asset.objects.values("location__name").annotate(count=Count("id")).order_by("-count")
    ]

    overdue_returns = Assignment.objects.filter(return_date__isnull=True, expected_return_date__lt=date.today()).count()

    return success_response(
        "Dashboard summary fetched",
        {
            "total_assets": total_assets,
            "assigned_assets": assigned_assets,
            "available_assets": available_assets,
            "maintenance_assets": maintenance_assets,
            "retired_assets": retired_assets,
            "expiring_licenses_30_days": expiring_licenses_30_days,
            "overdue_returns": overdue_returns,
            "recent_assignments": recent_assignments,
            "assets_by_category": assets_by_category,
            "assets_by_location": assets_by_location,
        },
    )
