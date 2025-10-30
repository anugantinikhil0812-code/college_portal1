from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, flash
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# ============================
# Dummy Credentials
# ============================

STUDENT_CREDENTIALS = {'email': 'student@example.com', 'password': 'student123'}
ADMIN_CREDENTIALS = {'username': 'admin', 'password': 'admin123'}

# ============================
# Static Data
# ============================

years = ['I Year', 'II Year', 'III Year', 'IV Year']
branches = ['CSE', 'ECE', 'EEE', 'MECH']
categories = ['Notes', 'Papers', 'Labs']

# ============================
# Landing and Static Pages
# ============================

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        return render_template('feedback.html', success=True)
    return render_template('feedback.html')

# ============================
# Student Routes
# ============================

@app.route('/student')
def student_entry():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    return redirect(url_for('student_home'))

@app.route('/student_login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if email == STUDENT_CREDENTIALS['email'] and password == STUDENT_CREDENTIALS['password']:
            session['student_logged_in'] = True
            session['student_email'] = email
            return redirect(url_for('student_dashboard'))
        return render_template('student_login.html', error="Invalid email or password")
    return render_template('student_login.html')

@app.route('/student_dashboard')
def student_dashboard():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    return render_template('student_dashboard.html')

@app.route('/student_home')
def student_home():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    return render_template('index.html', years=years)

@app.route('/student/<year>')
def student_branch_select(year):
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    return render_template('branches.html', year=year, branches=branches)

@app.route('/student/<year>/<branch>')
def student_subjects(year, branch):
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))

    branch_path = os.path.join('uploads', year, branch)
    subject_objs = []

    if os.path.exists(branch_path):
        for subject in os.listdir(branch_path):
            subject_path = os.path.join(branch_path, subject)
            if os.path.isdir(subject_path):
                files_by_category = {}
                for category in categories:
                    cat_path = os.path.join(subject_path, category)
                    if os.path.exists(cat_path):
                        files_by_category[category] = os.listdir(cat_path)
                subject_objs.append({'name': subject, 'files_by_category': files_by_category})

    return render_template('subjects.html', year=year, branch=branch, subjects=subject_objs)

@app.route('/student/<year>/<branch>/<subject>/<filename>')
def serve_subject_file(year, branch, subject, filename):
    base_path = os.path.join('uploads', year, branch, subject)
    for category in categories:
        cat_path = os.path.join(base_path, category)
        file_path = os.path.join(cat_path, filename)
        if os.path.exists(file_path):
            return send_from_directory(cat_path, filename)
    return "File not found", 404

@app.route('/student/<year>/<branch>/downloads')
def student_download(year, branch):
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    files_by_category = {
        'Assignments': ['assignment1.pdf', 'assignment2.pdf'],
        'Lecture Notes': ['week1.pdf', 'week2.pdf']
    }
    return render_template('student_download.html', year=year, branch=branch, files_by_category=files_by_category)

@app.route('/student_logout')
def student_logout():
    session.clear()
    return redirect(url_for('landing'))

# ============================
# Admin Routes
# ============================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_CREDENTIALS['username'] and password == ADMIN_CREDENTIALS['password']:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('admin_dashboard'))
        return render_template('admin_login.html', error="Invalid username or password")
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

@app.route('/admin/upload', methods=['GET', 'POST'])
def admin_upload():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        year = request.form['year']
        branch = request.form['branch']
        subject = request.form['subject']
        category = request.form['category']
        file = request.files['file']

        if file and year and branch and subject and category:
            folder = os.path.join('uploads', year, branch, subject, category)
            os.makedirs(folder, exist_ok=True)
            filepath = os.path.join(folder, file.filename)
            file.save(filepath)
            flash("✅ File uploaded successfully.", "success")
        else:
            flash("❌ Missing required fields.", "error")

    return render_template('admin_upload.html', years=years, branches=branches)

@app.route('/admin/delete', methods=['GET', 'POST'])
def admin_delete():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    files = []

    if request.method == 'POST':
        action = request.form.get('action')
        year = request.form.get('year')
        branch = request.form.get('branch')
        subject = request.form.get('subject')
        category = request.form.get('category')

        folder = os.path.join('uploads', year, branch)
        if subject:
            folder = os.path.join(folder, subject)
        if category:
            folder = os.path.join(folder, category)

        if action == 'show':
            if os.path.exists(folder):
                files = os.listdir(folder)
                if not files:
                    flash("No files found in the selected folder.", "info")
            else:
                flash(f"⚠️ Folder not found: {folder}", "warning")

        elif action == 'delete':
            filename = request.form.get('delete_file')
            filepath = os.path.join(folder, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
                flash(f"✅ Deleted {filename}", "success")
            else:
                flash("❌ File not found.", "error")

    return render_template('admin_delete.html', years=years, branches=branches, categories=categories, files=files)

@app.route('/admin_logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# ============================
# Run the App
# ============================

if __name__ == '__main__':
    app.run(debug=True)