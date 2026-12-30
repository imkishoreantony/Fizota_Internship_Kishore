"""Package APIs: create, list by city, update, delete."""
import math
import string
import uuid
from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request

import config
from auth import login_required

packages_bp = Blueprint("packages", __name__, url_prefix="/api/packages")

CATEGORIES = ["Family", "Couple", "Friends", "Solo"]
FIELDS = [
    "package_name",
    "city_name",
    "package_price",
    "package_total_days",
    "package_category",
    "package_image",
]


def clean_city(value):
    """' kuala   LUMPUR ' -> 'Kuala Lumpur', so one city is never stored two ways."""
    return string.capwords(value)


def package_json(package):
    return {
        "id": str(package["_id"]),
        **{field: package[field] for field in FIELDS},
        "created_by": {
            "id": str(package["created_by"]["id"]),
            "name": package["created_by"]["name"],
        },
    }


def image_extension(head):
    """Tell the image type from its first bytes, not from its file name."""
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    return None


def delete_uploaded_image(path):
    """Remove an image a user uploaded. Sample images and web links are left alone."""
    name = path.removeprefix("/uploads/")
    if path.startswith("/uploads/") and "/" not in name:
        (config.UPLOAD_DIR / name).unlink(missing_ok=True)


def validate(data, image_file, existing=None):
    """Return (values, errors). With `existing` (an update), missing fields are skipped."""
    values, errors = {}, {}

    def wanted(field):
        return existing is None or field in data

    if wanted("package_name"):
        name = str(data.get("package_name") or "").strip()
        if 3 <= len(name) <= 120:
            values["package_name"] = name
        else:
            errors["package_name"] = "Package name must be 3 to 120 characters."

    if wanted("city_name"):
        city = clean_city(str(data.get("city_name") or ""))
        if 2 <= len(city) <= 60 and "/" not in city:
            values["city_name"] = city
        else:
            errors["city_name"] = "Enter a city name."

    if wanted("package_price"):
        try:
            price = float(data.get("package_price"))
        except (TypeError, ValueError):
            price = math.nan
        if math.isfinite(price) and 0 < price <= 100_000_000:
            values["package_price"] = int(price) if price.is_integer() else round(price, 2)
        else:
            errors["package_price"] = "Enter a price above 0."

    if wanted("package_total_days"):
        try:
            days = int(str(data.get("package_total_days")))
        except ValueError:
            days = 0
        if 1 <= days <= 60:
            values["package_total_days"] = days
        else:
            errors["package_total_days"] = "Total days must be a whole number from 1 to 60."

    if wanted("package_category"):
        category = str(data.get("package_category") or "").strip().capitalize()
        if category in CATEGORIES:
            values["package_category"] = category
        else:
            errors["package_category"] = f"Choose one of: {', '.join(CATEGORIES)}."

    # The image is either an uploaded file or a link.
    if image_file is None and wanted("package_image"):
        link = str(data.get("package_image") or "").strip()
        unchanged = existing is not None and link == existing["package_image"]
        if link.startswith(("http://", "https://")) or unchanged:
            values["package_image"] = link
        else:
            errors["package_image"] = "Upload an image, or give a link starting with https://."
    elif image_file is not None:
        extension = image_extension(image_file.stream.read(12))
        image_file.stream.seek(0)
        if extension is None:
            errors["package_image"] = "The image must be a PNG, JPG or WebP file."
        elif not errors:  # save to disk only when everything else is valid
            filename = f"{uuid.uuid4().hex}.{extension}"
            config.UPLOAD_DIR.mkdir(exist_ok=True)
            image_file.save(config.UPLOAD_DIR / filename)
            values["package_image"] = f"/uploads/{filename}"

    return values, errors


def read_request():
    """Accept multipart/form-data (with a file) or plain JSON."""
    if request.is_json:
        data = request.get_json(silent=True)
        return (data if isinstance(data, dict) else {}), None
    image = request.files.get("package_image")
    return request.form.to_dict(), image if image and image.filename else None


def find_own_package(package_id):
    """Return (package, None), or (None, error response)."""
    package = None
    if ObjectId.is_valid(package_id):
        package = current_app.db.packages.find_one({"_id": ObjectId(package_id)})
    if package is None:
        return None, (jsonify(message="Package not found."), 404)
    if package["created_by"]["id"] != g.user["_id"]:
        return None, (jsonify(message="You can only change packages you created."), 403)
    return package, None


@packages_bp.post("")
@login_required
def create_package():
    values, errors = validate(*read_request())
    if errors:
        return jsonify(message="Please check the form.", errors=errors), 400
    package = {
        **values,
        "created_by": {"id": g.user["_id"], "name": g.user["name"]},
        "created_at": datetime.now(timezone.utc),
    }
    current_app.db.packages.insert_one(package)
    return jsonify(message="Package created.", package=package_json(package)), 201


@packages_bp.get("")
def get_packages():
    """?city_name=Singapore gives that city's packages; without it, all packages."""
    city = clean_city(request.args.get("city_name", ""))
    query = {"city_name": city} if city else {}
    packages = [
        package_json(p)
        for p in current_app.db.packages.find(query).sort("package_price", 1)
    ]
    return jsonify(city_name=city or None, total=len(packages), packages=packages)


@packages_bp.put("/<package_id>")
@login_required
def update_package(package_id):
    package, error = find_own_package(package_id)
    if error:
        return error
    values, errors = validate(*read_request(), existing=package)
    if errors:
        return jsonify(message="Please check the form.", errors=errors), 400
    if not values:
        return jsonify(message="Send at least one field to update."), 400

    current_app.db.packages.update_one({"_id": package["_id"]}, {"$set": values})
    if values.get("package_image", package["package_image"]) != package["package_image"]:
        delete_uploaded_image(package["package_image"])
    return jsonify(message="Package updated.", package=package_json({**package, **values}))


@packages_bp.delete("/<package_id>")
@login_required
def delete_package(package_id):
    package, error = find_own_package(package_id)
    if error:
        return error
    current_app.db.packages.delete_one({"_id": package["_id"]})
    delete_uploaded_image(package["package_image"])
    return jsonify(message="Package deleted.")
