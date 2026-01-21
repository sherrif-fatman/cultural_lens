from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render
import json
import logging

logger = logging.getLogger(__name__)


def home(request):
    steps = [
        {"title": "Discover", "desc": "Stakeholder interviews & market scan."},
        {"title": "Diagnose", "desc": "Map value drivers & bottlenecks."},
        {"title": "Design",   "desc": "Prioritised initiatives & KPIs."},
        {"title": "Deliver",  "desc": "Execution sprints with coaching."},
        {"title": "Embed",    "desc": "Governance & culture cues to sustain gains."},
    ]
    placeholders = [1, 2, 3]
    return render(request, "home.html", {"steps": steps, "placeholders": placeholders})

def about(request):
    context = {
        "values": [1, 2, 3],   # how many “principles” cards to render
        "leaders": [1, 2, 3],  # how many team cards to render
    }
    return render(request, "about.html", context)
