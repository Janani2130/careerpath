from django.contrib import admin
from .models import Skill, Question, Job, Course, TestResult, Profile, Post, Reply

for m in (Skill, Question, Job, Course, TestResult, Profile, Post, Reply):
    admin.site.register(m)
