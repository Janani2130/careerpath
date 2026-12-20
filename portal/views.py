from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm
from .models import Course, Job, Post, Profile, Question, Reply, Skill, TestResult

PASS_MARK = 60


def latest_scores(user):
    # last attempt for each skill is the one that counts
    scores = {}
    for r in TestResult.objects.filter(user=user).order_by("taken_at"):
        scores[r.skill_id] = r.score
    return scores


def get_badge(score):
    if score >= 80:
        return "Gold"
    if score >= PASS_MARK:
        return "Silver"
    return None


def job_matches(scores):
    result = []
    for job in Job.objects.prefetch_related("skills"):
        skills = list(job.skills.all())
        if not skills:
            continue
        total = sum(scores.get(s.id, 0) for s in skills)
        missing = [s for s in skills if scores.get(s.id, 0) < PASS_MARK]
        result.append({"job": job, "percent": total // len(skills), "missing": missing})
    result.sort(key=lambda x: x["percent"], reverse=True)
    return result


def learning_path(scores):
    # weakest skill comes first, course level depends on the score
    steps = []
    for skill in Skill.objects.all():
        if skill.id in scores and scores[skill.id] < PASS_MARK:
            level = 1 if scores[skill.id] < 40 else 2
            course = Course.objects.filter(skill=skill, level=level).first()
            steps.append({"skill": skill, "score": scores[skill.id], "course": course})
    steps.sort(key=lambda s: s["score"])
    return steps


def home(request):
    return render(request, "home.html")


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "register.html", {"form": form})


@login_required
def dashboard(request):
    scores = latest_scores(request.user)
    skills = Skill.objects.all()
    rows = []
    for s in skills:
        sc = scores.get(s.id)
        rows.append({"skill": s, "score": sc, "badge": get_badge(sc) if sc is not None else None})
    chart = {"labels": [s.name for s in skills], "data": [scores.get(s.id, 0) for s in skills]}
    context = {
        "rows": rows,
        "chart": chart,
        "path": learning_path(scores),
        "jobs": job_matches(scores)[:3],
        "tested": len(scores),
    }
    return render(request, "dashboard.html", context)


@login_required
def take_test(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)
    questions = list(Question.objects.filter(skill=skill))
    if not questions:
        messages.error(request, "No questions added for this skill yet.")
        return redirect("dashboard")
    if request.method == "POST":
        correct = 0
        for q in questions:
            if request.POST.get(f"q{q.id}") == q.answer:
                correct += 1
        score = correct * 100 // len(questions)
        TestResult.objects.create(user=request.user, skill=skill, score=score)
        messages.success(request, f"{skill.name} test: {correct}/{len(questions)} correct ({score}%)")
        return redirect("dashboard")
    return render(request, "test.html", {"skill": skill, "questions": questions})


@login_required
def jobs(request):
    scores = latest_scores(request.user)
    return render(request, "jobs.html", {"matches": job_matches(scores), "tested": len(scores)})


@login_required
def insights(request):
    demand = Skill.objects.annotate(n=Count("job")).order_by("-n")
    chart = {"labels": [s.name for s in demand], "data": [s.n for s in demand]}
    return render(request, "insights.html", {"chart": chart, "jobs": Job.objects.all(), "total": Job.objects.count()})


@login_required
def forum(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        body = request.POST.get("body", "").strip()
        if title and body:
            Post.objects.create(user=request.user, title=title, body=body)
        return redirect("forum")
    posts = Post.objects.select_related("user").prefetch_related("replies__user")
    return render(request, "forum.html", {"posts": posts})


@login_required
def reply(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    body = request.POST.get("body", "").strip()
    if request.method == "POST" and body:
        Reply.objects.create(post=post, user=request.user, body=body)
    return redirect("forum")


@login_required
def profile(request):
    p, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=p)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved. Here is your resume.")
        return redirect("resume")
    return render(request, "profile.html", {"form": form})


@login_required
def resume(request):
    p, _ = Profile.objects.get_or_create(user=request.user)
    scores = latest_scores(request.user)
    verified = [
        {"skill": s, "score": scores[s.id], "badge": get_badge(scores[s.id])}
        for s in Skill.objects.all()
        if scores.get(s.id, 0) >= PASS_MARK
    ]
    projects = [x.strip() for x in p.projects.splitlines() if x.strip()]
    return render(request, "resume.html", {"p": p, "verified": verified, "projects": projects})
