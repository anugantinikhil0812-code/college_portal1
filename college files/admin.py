from flask import Blueprint, render_template, request, redirect, session, flash, url_for
import os, sqlite3
from werkzeug.utils import secure_filename

admin_bp = Blueprint('admin', __name__, template_folder='templates')

UPLOAD_FOLDER = 'uploads'
branches = ["CSE", "CSM", "CSD", "ECE", "MECH", "EEE"]
years = ["1st", "2nd", "3rd", "4th"]
categories = ["Notes", "Papers", "Labs"]

# ✅ Admin login validation
def validate_admin(username, password):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result

# ✅ Login route
@admin_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        if not username or not password:
            flash("Please enter both username and password.", "error")
        elif validate_admin(username, password):
            session['admin'] = username
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash("Invalid username or password.", "error")
    return render_template('admin_login.html')

# ✅ Dashboard
@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin.admin_login'))
    return render_template('admin_dashboard.html', years=years, branches=branches)

# ✅ Unified Upload Route
@admin_bp.route('/admin/upload', methods=['GET', 'POST'])
def admin_upload():
    if 'admin' not in session:
        return redirect(url_for('admin.admin_login'))

    if request.method == 'POST':
        year = request.form['year']
        branch = request.form['branch']
        category = request.form.get('category')
        subject = request.form.get('subject')
        file = request.files.get('file') or request.files.get('pdf')

        if not year or not branch or not file:
            flash("Year, branch, and file are required.", "error")
            return redirect(url_for('admin.admin_upload'))

        # Determine upload path
        if subject:
            path = os.path.join(UPLOAD_FOLDER, year, branch, subject)
        elif category:
            path = os.path.join(UPLOAD_FOLDER, year, branch, category)
        else:
            flash("Either subject or category must be selected.", "error")
            return redirect(url_for('admin.admin_upload'))

        os.makedirs(path, exist_ok=True)
        filename = secure_filename(file.filename)
        file_path = os.path.join(path, filename)

        if os.path.exists(file_path):
            flash(f"File '{filename}' already exists in {path}.", "warning")
        else:
            file.save(file_path)
            flash(f"File '{filename}' uploaded successfully to {path}.", "success")

        return redirect(url_for('admin.admin_upload'))

    return render_template('admin_upload.html', years=years, branches=branches, categories=categories)

# ✅ Improved Delete Route (fully integrated)
@admin_bp.route('/admin/delete', methods=['GET', 'POST'])
def admin_delete():
    if 'admin' not in session:
        return redirect(url_for('admin.admin_login'))

    files = []
    selected_path = None

    if request.method == 'POST':
        action = request.form.get('action')
        year = request.form.get('year')
        branch = request.form.get('branch')
        category = request.form.get('category')
        subject = request.form.get('subject')
        filename = request.form.get('delete_file')

        # Validate inputs
        if not year or not branch:
            flash("Year and branch are required.", "error")
            return render_template('admin_delete.html', years=years, branches=branches, categories=categories)

        # Resolve path
        if subject:
            selected_path = os.path.join(UPLOAD_FOLDER, year, branch, subject)
        elif category:
            selected_path = os.path.join(UPLOAD_FOLDER, year, branch, category)

        if not selected_path or not os.path.exists(selected_path):
            flash("Selected path does not exist.", "error")
            return render_template('admin_delete.html', years=years, branches=branches, categories=categories)

        # Show files
        if action == 'show':
            try:
                files = [f for f in os.listdir(selected_path) if os.path.isfile(os.path.join(selected_path, f))]
                if not files:
                    flash("No files found in the selected path.", "info")
            except Exception as e:
                flash(f"Error reading files: {str(e)}", "error")

        # Delete file
        elif action == 'delete' and filename:
            filename = secure_filename(filename)
            full_path = os.path.join(selected_path, filename)
            try:
                if os.path.exists(full_path):
                    os.remove(full_path)
                    flash(f"Deleted '{filename}' successfully.", "success")
                else:
                    flash("File not found.", "error")
            except Exception as e:
                flash(f"Error deleting file: {str(e)}", "error")

            # Refresh file list after deletion
            files = [f for f in os.listdir(selected_path) if os.path.isfile(os.path.join(selected_path, f))]

    return render_template('admin_delete.html', years=years, branches=branches, categories=categories, files=files)

# ✅ Logout
@admin_bp.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('landing'))