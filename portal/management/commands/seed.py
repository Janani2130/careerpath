from django.core.management.base import BaseCommand
from portal.models import Course, Job, Question, Skill

QUESTIONS = {
    "Python": [
        ("What is the output of len([1,2,3])?", "2", "3", "4", "Error", "b"),
        ("Which keyword is used to define a function?", "func", "def", "define", "fun", "b"),
        ("Which of these is immutable?", "list", "dict", "tuple", "set", "c"),
        ("What is the value of 2**3?", "6", "8", "9", "5", "b"),
        ("Which method adds an item at the end of a list?", "add", "append", "insert_end", "push", "b"),
    ],
    "SQL": [
        ("Which command is used to fetch data from a table?", "GET", "SELECT", "FETCH", "OPEN", "b"),
        ("Which clause is used to filter rows?", "WHERE", "ORDER BY", "GROUP BY", "LIMIT", "a"),
        ("A primary key must be...", "Duplicate", "Unique and not null", "Always null", "Always text", "b"),
        ("Which keyword combines rows from two tables on a matching column?", "JOIN", "MERGE", "COMBINE", "ATTACH", "a"),
        ("What does COUNT(*) do?", "Adds values", "Counts rows", "Deletes rows", "Sorts rows", "b"),
    ],
    "HTML/CSS": [
        ("Which tag gives the largest heading?", "<h6>", "<head>", "<h1>", "<heading>", "c"),
        ("Which CSS property changes text colour?", "font-color", "color", "text-color", "fg", "b"),
        ("Which tag is used for a hyperlink?", "<link>", "<a>", "<href>", "<url>", "b"),
        ("Which selector targets class box?", "#box", ".box", "box", "*box", "b"),
        ("Which property sets the background colour?", "background-color", "bgcolour", "back", "bg", "a"),
    ],
    "JavaScript": [
        ("Which keyword declares a constant?", "var", "let", "const", "final", "c"),
        ("What does typeof 'hello' return?", "string", "text", "char", "undefined", "a"),
        ("Which method adds an element at the end of an array?", "push", "add", "append", "pushEnd", "a"),
        ("What does === check?", "Only assigns", "Only value", "Value and type", "Not equal", "c"),
        ("How do you print in the browser console?", "print()", "console.log()", "echo()", "log.console()", "b"),
    ],
    "Django": [
        ("Which file contains the URL routes?", "models.py", "urls.py", "admin.py", "apps.py", "b"),
        ("Which command creates a new app?", "startapp", "newapp", "createapp", "makeapp", "a"),
        ("Which command applies migrations?", "runserver", "migrate", "shell", "check", "b"),
        ("Django follows which pattern?", "MVT", "MVP", "MVVM", "Singleton", "a"),
        ("Where are database tables defined?", "views.py", "models.py", "templates", "urls.py", "b"),
    ],
    "Git": [
        ("Which command saves changes to the local repo?", "git push", "git commit", "git pull", "git clone", "b"),
        ("Which command uploads commits to GitHub?", "git push", "git save", "git send", "git upload", "a"),
        ("Which command copies a remote repo to your system?", "git copy", "git clone", "git get", "git fetchall", "b"),
        ("What does git status show?", "Commit history", "State of working files", "Remote URL", "Only branches", "b"),
        ("Which command creates a new branch?", "git branch name", "git new name", "git split name", "git make name", "a"),
    ],
}

COURSES = {
    "Python": [("Python Tutorial", "W3Schools", "https://www.w3schools.com/python/"),
               ("The Python Tutorial", "Python.org", "https://docs.python.org/3/tutorial/")],
    "SQL": [("SQL Tutorial", "W3Schools", "https://www.w3schools.com/sql/"),
            ("SQLite Tutorial", "sqlitetutorial.net", "https://www.sqlitetutorial.net/")],
    "HTML/CSS": [("HTML Tutorial", "W3Schools", "https://www.w3schools.com/html/"),
                 ("Learn Web Development", "MDN", "https://developer.mozilla.org/en-US/docs/Learn")],
    "JavaScript": [("JavaScript Tutorial", "W3Schools", "https://www.w3schools.com/js/"),
                   ("The Modern JavaScript Tutorial", "javascript.info", "https://javascript.info/")],
    "Django": [("Django Tutorial", "W3Schools", "https://www.w3schools.com/django/"),
               ("Writing your first Django app", "Django Docs", "https://docs.djangoproject.com/en/stable/intro/tutorial01/")],
    "Git": [("Pro Git Book", "git-scm.com", "https://git-scm.com/book/en/v2"),
            ("Learn Git Branching", "learngitbranching.js.org", "https://learngitbranching.js.org/")],
}

JOBS = [
    ("Python Developer Trainee", "TechNova Solutions", "Chennai", "3 - 4 LPA", ["Python", "SQL", "Git"]),
    ("Django Full Stack Developer", "CodeCraft Labs", "Coimbatore", "4 - 6 LPA", ["Python", "Django", "HTML/CSS", "JavaScript", "SQL"]),
    ("Frontend Developer", "WebWorks Studio", "Remote", "3 - 5 LPA", ["HTML/CSS", "JavaScript", "Git"]),
    ("Backend Developer Trainee", "CloudNest", "Bangalore", "4 - 5 LPA", ["Python", "Django", "SQL"]),
    ("Database Associate", "DataBridge", "Hyderabad", "3 - 4 LPA", ["SQL", "Python"]),
    ("Junior Web Developer", "PixelPoint Infotech", "Salem", "2.5 - 4 LPA", ["HTML/CSS", "JavaScript", "Django", "Git"]),
]


class Command(BaseCommand):
    help = "Adds sample skills, questions, jobs and courses"

    def handle(self, *args, **kwargs):
        if Skill.objects.exists():
            self.stdout.write("Data already there, skipping.")
            return
        skills = {}
        for name, qs in QUESTIONS.items():
            skill = Skill.objects.create(name=name)
            skills[name] = skill
            for t, a, b, c, d, ans in qs:
                Question.objects.create(skill=skill, text=t, option_a=a, option_b=b, option_c=c, option_d=d, answer=ans)
            for level, (title, platform, url) in enumerate(COURSES[name], start=1):
                Course.objects.create(skill=skill, title=title, platform=platform, url=url, level=level)
        for title, company, location, salary, req in JOBS:
            job = Job.objects.create(title=title, company=company, location=location, salary=salary,
                                     description=f"Required skills: {', '.join(req)}")
            job.skills.set([skills[r] for r in req])
        self.stdout.write(self.style.SUCCESS("Sample data added."))
