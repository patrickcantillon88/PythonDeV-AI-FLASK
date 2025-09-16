from flask import Flask, request, redirect, url_for, render_template_string, flash

app = Flask(__name__)
app.secret_key = "dev-only-secret"  # enables flash() messages

# --- In-memory "database" for demo purposes ---
submissions = []  # each item: {"id": int, "student": str, "subject": str, "answer": str, "grade": str|None}
_counter = 1

# --- Base HTML template (kept inline for single-file demo) ---
BASE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>School Homework Portal</title>
  <style>
    body { font-family: system-ui, Arial, sans-serif; margin: 2rem; }
    header { display:flex; gap:1rem; align-items:center; margin-bottom:1rem; }
    nav a { margin-right: .75rem; }
    form { display:grid; gap:.5rem; max-width: 560px; }
    input, select, textarea, button { padding:.5rem; font-size:1rem; }
    table { border-collapse: collapse; width:100%; margin-top:1rem; }
    th, td { border:1px solid #ddd; padding:.5rem; text-align:left; }
    .ok { background:#e6ffed; border:1px solid #b7eb8f; padding:.5rem; margin:.5rem 0; }
  </style>
</head>
<body>
  <header>
    <h2>🏫 School Homework Portal</h2>
  </header>
  <nav>
    <a href="{{ url_for('home') }}">Home</a>
    <a href="{{ url_for('submit_homework') }}">Submit Homework (Student)</a>
    <a href="{{ url_for('teacher_dashboard') }}">Teacher Dashboard</a>
  </nav>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for m in messages %}
        <div class="ok">{{ m }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  {% block content %}{% endblock %}
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(
        BASE + """
        {% block content %}
        <p>Welcome! Students can submit homework; teachers can view and grade.</p>
        <ul>
          <li>Students: go to <b>Submit Homework</b></li>
          <li>Teachers: open the <b>Teacher Dashboard</b> to review/grade</li>
        </ul>
        {% endblock %}
        """
    )

@app.route("/submit", methods=["GET", "POST"])
def submit_homework():
    global _counter
    if request.method == "POST":
        student = request.form.get("student", "").strip()
        subject = request.form.get("subject", "").strip()
        answer = request.form.get("answer", "").strip()

        if not student or not subject or not answer:
            flash("Please fill in all fields.")
        else:
            submissions.append({
                "id": _counter,
                "student": student,
                "subject": subject,
                "answer": answer,
                "grade": None,
            })
            _counter += 1
            flash(f"Thanks, {student}! Your {subject} homework was submitted.")
            # Normalize student name for redirect
            return redirect(url_for("student_view", name=student.lower()))

    return render_template_string(
        BASE + """
        {% block content %}
        <h3>Submit Homework</h3>
        <form method="post">
          <label>Student name</label>
          <input name="student" placeholder="e.g., Alice Nguyen" />

          <label>Subject</label>
          <select name="subject">
            <option value="Math">Math</option>
            <option value="Science">Science</option>
            <option value="English">English</option>
            <option value="History">History</option>
          </select>

          <label>Answer</label>
          <textarea name="answer" rows="6" placeholder="Paste your work or type your answers here..."></textarea>

          <button type="submit">Submit</button>
        </form>
        {% endblock %}
        """
    )

@app.route("/student/<name>")
def student_view(name):
    # Normalize name for comparison
    my_subs = [s for s in submissions if s["student"].lower() == name.lower()]
    return render_template_string(
        BASE + """
        {% block content %}
        <h3>Student View — {{ name }}</h3>
        {% if my_subs %}
          <table>
            <tr><th>ID</th><th>Subject</th><th>Answer</th><th>Grade</th></tr>
            {% for s in my_subs %}
            <tr>
              <td>{{ s.id }}</td>
              <td>{{ s.subject }}</td>
              <td>{{ s.answer }}</td>
              <td>{{ s.grade or "—" }}</td>
            </tr>
            {% endfor %}
          </table>
        {% else %}
          <p>No submissions yet.</p>
        {% endif %}
        {% endblock %}
        """,
        name=name, my_subs=my_subs
    )

@app.route("/teacher")
def teacher_dashboard():
    return render_template_string(
        BASE + """
        {% block content %}
        <h3>Teacher Dashboard</h3>
        {% if submissions %}
          <table>
            <tr><th>ID</th><th>Student</th><th>Subject</th><th>Answer</th><th>Grade</th><th>Actions</th></tr>
            {% for s in submissions %}
            <tr>
              <td>{{ s.id }}</td>
              <td><a href="{{ url_for('student_view', name=s.student) }}">{{ s.student }}</a></td>
              <td>{{ s.subject }}</td>
              <td>{{ s.answer }}</td>
              <td>{{ s.grade or "Not graded" }}</td>
              <td>
                <form method="post" action="{{ url_for('grade_submission', sub_id=s.id) }}">
                  <select name="grade">
                    <option value="A">A</option>
                    <option value="B">B</option>
                    <option value="C">C</option>
                    <option value="Needs Improvement">Needs Improvement</option>
                  </select>
                  <button type="submit">Save</button>
                </form>
              </td>
            </tr>
            {% endfor %}
          </table>
        {% else %}
          <p>No submissions yet.</p>
        {% endif %}
        {% endblock %}
        """,
        submissions=submissions
    )

@app.route("/grade/<int:sub_id>", methods=["POST"])
def grade_submission(sub_id):
    grade = request.form.get("grade")
    for s in submissions:
        if s["id"] == sub_id:
            s["grade"] = grade
            flash(f"Graded submission #{sub_id} as '{grade}'.")
            break
    return redirect(url_for("teacher_dashboard"))

if __name__ == "__main__":
    app.run(debug=True)