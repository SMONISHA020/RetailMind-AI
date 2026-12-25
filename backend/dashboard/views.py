from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):
    return render(request, 'dashboard.html', {
        'active_page': 'dashboard',
        'demo_data': True,
    })


@login_required
def analytics(request):
    return render(request, 'analytics.html', {
        'active_page': 'analytics',
        'demo_data': True,
    })


@login_required
def predictions(request):
    return render(request, 'predictions.html', {
        'active_page': 'predictions',
        'demo_data': True,
    })


@login_required
def agents(request):
    return render(request, 'agents.html', {
        'active_page': 'agents',
        'demo_data': True,
    })


@login_required
def collaboration(request):
    return render(request, 'collaboration.html', {
        'active_page': 'collaboration',
        'demo_data': True,
    })


@login_required
def reports(request):
    return render(request, 'reports.html', {
        'active_page': 'reports',
        'demo_data': True,
    })


@login_required
def settings(request):
    return render(request, 'settings.html', {
        'active_page': 'settings',
        'demo_data': True,
    })

# Create your views here.
