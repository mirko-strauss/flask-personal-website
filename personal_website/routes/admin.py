"""Admin area: edit the profile and manage projects (CRUD).

Every route here is protected with @login_required.
Uploaded images are validated (type + max. 5 MB), converted to a
base64 data URI and stored directly in the database.

Fixes compared to the original course code:
- added missing imports (base64, flash, redirect, url_for)
- data URI was built as "data:image/image/jpeg" -> now "data:image/jpeg"
- data_uri was not initialised in edit_project -> NameError
- editing a project no longer forces a new image upload
"""

import base64

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..routes.auth import login_required
from ..db import get_connection

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
@admin_bp.get("/")
@login_required
def admin():
    return render_template("admin/admin.html")


# ---------------------------------------------------------------------------
# Profile (personal_info table, always one row with info_id = 1)
# ---------------------------------------------------------------------------
@admin_bp.route("/edit-profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    # POST: save the submitted form
    if request.method == "POST":
        error = None
        data_uri = None
        full_name = request.form["full_name"]
        bio = request.form["bio"]
        location = request.form["location"]
        email = request.form["email"]
        picture = request.files["picture"]

        # Required fields
        if not full_name:
            error = "Full name is required"
        elif not bio:
            error = "Bio is required"
        elif not location:
            error = "Location is required"
        elif not email:
            error = "Email is required"

        # Optional image: check type and size, then encode as base64
        if picture:
            allowed_types = ["image/jpeg", "image/png", "image/jpg"]
            media_type = picture.mimetype
            if media_type not in allowed_types:
                error = "Invalid file type. Please upload an image file"
            else:
                image_bytes = picture.read()
                if len(image_bytes) > 5000000:
                    error = "Image file is too large. Max size is 5MB"
                else:
                    base64_data = base64.b64encode(image_bytes).decode("utf-8")
                    # media_type already contains "image/...", so no extra prefix
                    data_uri = f"data:{media_type};base64,{base64_data}"

        if error is None:
            conn = get_connection()
            cur = conn.cursor()
            # UPSERT: insert row 1, or update it if it already exists
            if data_uri is None:
                # No new image -> keep the current picture
                cur.execute(
                    """
                    INSERT INTO personal_info (info_id, full_name, bio, location, email)
                    VALUES (1, %s, %s, %s, %s)
                    ON CONFLICT (info_id)
                    DO UPDATE SET
                        full_name = EXCLUDED.full_name,
                        bio = EXCLUDED.bio,
                        location = EXCLUDED.location,
                        email = EXCLUDED.email
                    """,
                    (full_name, bio, location, email),
                )
            else:
                # New image -> save it together with the text fields
                cur.execute(
                    """
                    INSERT INTO personal_info (info_id, full_name, bio, location, email, picture)
                    VALUES (1, %s, %s, %s, %s, %s)
                    ON CONFLICT (info_id)
                    DO UPDATE SET
                        full_name = EXCLUDED.full_name,
                        bio = EXCLUDED.bio,
                        location = EXCLUDED.location,
                        email = EXCLUDED.email,
                        picture = EXCLUDED.picture
                    """,
                    (full_name, bio, location, email, data_uri),
                )
            conn.commit()
            cur.close()
            conn.close()
        else:
            flash(error)
        # Post/Redirect/Get: reload the form so a refresh doesn't resubmit
        return redirect(url_for("admin.edit_profile"))

    # GET: load current data to pre-fill the form
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM personal_info")
    personal_info = cur.fetchone()
    cur.close()
    conn.close()

    # Empty strings if no profile exists yet
    data = {
        "full_name": personal_info[1] if personal_info else "",
        "bio": personal_info[2] if personal_info else "",
        "location": personal_info[3] if personal_info else "",
        "email": personal_info[4] if personal_info else "",
        "picture": personal_info[5] if personal_info else "",
    }
    return render_template("admin/edit-profile.html", data=data)


# ---------------------------------------------------------------------------
# Projects: list
# ---------------------------------------------------------------------------
@admin_bp.route("/edit-projects")
@login_required
def edit_projects():
    conn = get_connection()
    cur = conn.cursor()
    # ORDER BY keeps the list in a stable order
    cur.execute("SELECT * FROM projects ORDER BY project_id")
    result_from_projects = cur.fetchall()
    cur.close()
    conn.close()

    projects = []
    for project in result_from_projects:
        projects.append(
            {
                "id": project[0],
                "name": project[1],
                "demo_url": project[2],
                "image": project[3],
                "description": project[4],
            }
        )
    return render_template("admin/edit-projects.html", projects=projects)


# ---------------------------------------------------------------------------
# Projects: delete (POST only, so a simple link or prefetch can't delete)
# ---------------------------------------------------------------------------
@admin_bp.post("/delete-project/<int:id>")
@login_required
def delete_project(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM projects WHERE project_id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("admin.edit_projects"))


# ---------------------------------------------------------------------------
# Projects: edit
# ---------------------------------------------------------------------------
@admin_bp.route("/edit-project/<int:id>", methods=["GET", "POST"])
@login_required
def edit_project(id):
    # POST: save changes
    if request.method == "POST":
        error = None
        data_uri = None
        name = request.form["name"]
        demo_url = request.form["demo_url"]
        description = request.form["description"]
        image = request.files["image"]

        # Required fields (image is optional -> old image stays)
        if not name:
            error = "Project name is required"
        elif not demo_url:
            error = "Demo URL is required"
        elif not description:
            error = "Description is required"

        # Optional new image: validate and encode
        if image:
            allowed_types = ["image/jpeg", "image/png", "image/jpg"]
            media_type = image.mimetype
            if media_type not in allowed_types:
                error = "Invalid file type. Please upload an image file"
            else:
                image_bytes = image.read()
                if len(image_bytes) > 5000000:
                    error = "Image file is too large. Max size is 5MB"
                else:
                    base64_data = base64.b64encode(image_bytes).decode("utf-8")
                    data_uri = f"data:{media_type};base64,{base64_data}"

        if error is None:
            conn = get_connection()
            cur = conn.cursor()
            if data_uri is None:
                # Text fields only
                cur.execute(
                    """
                    UPDATE projects
                    SET project_name = %s, demo_url = %s, description = %s
                    WHERE project_id = %s
                    """,
                    (name, demo_url, description, id),
                )
            else:
                # Text fields + new image
                cur.execute(
                    """
                    UPDATE projects
                    SET project_name = %s, demo_url = %s, image = %s, description = %s
                    WHERE project_id = %s
                    """,
                    (name, demo_url, data_uri, description, id),
                )
            conn.commit()
            cur.close()
            conn.close()
            return redirect(url_for("admin.edit_projects"))
        # Validation failed: show the message on the form
        flash(error)
        return redirect(url_for("admin.edit_project", id=id))

    # GET: load the project to pre-fill the form
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM projects WHERE project_id = %s", (id,))
    project = cur.fetchone()
    cur.close()
    conn.close()

    # Unknown id -> 404 page with the correct status code
    if project is None:
        return render_template("404.html"), 404

    data = {
        "id": project[0],
        "name": project[1],
        "demo_url": project[2],
        "image": project[3],
        "description": project[4],
    }
    return render_template("admin/edit-project.html", data=data)


# ---------------------------------------------------------------------------
# Projects: create
# ---------------------------------------------------------------------------
@admin_bp.route("/add-project", methods=["GET", "POST"])
@login_required
def add_project():
    # POST: insert a new project
    if request.method == "POST":
        error = None
        data_uri = None
        name = request.form["name"]
        demo_url = request.form["demo_url"]
        description = request.form["description"]
        image = request.files["image"]

        # Required fields
        if not name:
            error = "Project name is required"
        elif not demo_url:
            error = "Demo URL is required"
        elif not description:
            error = "Description is required"

        # Optional image: validate and encode
        if image:
            allowed_types = ["image/jpeg", "image/png", "image/jpg"]
            media_type = image.mimetype
            if media_type not in allowed_types:
                error = "Invalid file type. Please upload an image file"
            else:
                image_bytes = image.read()
                if len(image_bytes) > 5000000:
                    error = "Image file is too large. Max size is 5MB"
                else:
                    base64_data = base64.b64encode(image_bytes).decode("utf-8")
                    data_uri = f"data:{media_type};base64,{base64_data}"

        if error is None:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO projects (project_name, demo_url, image, description)
                VALUES (%s, %s, %s, %s)
                """,
                (name, demo_url, data_uri, description),
            )
            conn.commit()
            cur.close()
            conn.close()
            return redirect(url_for("admin.edit_projects"))
        flash(error)
        return redirect(url_for("admin.add_project"))

    # GET: empty form
    return render_template("admin/add-project.html")
