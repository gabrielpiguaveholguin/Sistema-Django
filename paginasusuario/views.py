from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods
from .forms import TareaForm
from .models import Tarea


def v_paginainicio(request):
    return render(request, 'paginainicio.html')


@require_http_methods(['GET', 'POST'])
def v_paginaregistro(request):
    # UserCreationForm valida contraseñas y usuarios duplicados.
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    error = ''
    if request.method == 'POST' and form.is_valid():
        try:
            user = form.save()
        except IntegrityError:
            error = 'El nombre de usuario ya existe.'
        else:
            login(request, user)
            return redirect('paginatareas')
    return render(request, 'paginaregistro.html', {'form': form, 'error': error})


@require_http_methods(['GET', 'POST'])
def v_paginasesion(request):
    # AuthenticationForm utiliza authenticate internamente.
    form = AuthenticationForm(request, data=request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('paginatareas')
    return render(request, 'paginasesion.html', {'form': form})


@login_required
@require_POST
def v_cerrarsesion(request):
    logout(request)
    return redirect('paginainicial')


@login_required
def v_paginatareas(request):
    tareas = Tarea.objects.filter(user=request.user, fecha_completada__isnull=True)
    return render(request, 'paginatareas.html', {
        'tareas': tareas, 'tipopagina': 'Tareas Pendientes',
    })


@login_required
def v_tareascompletadas(request):
    tareas = Tarea.objects.filter(
        user=request.user, fecha_completada__isnull=False,
    ).order_by('-fecha_completada')
    return render(request, 'paginatareas.html', {
        'tareas': tareas, 'tipopagina': 'Tareas Completadas',
    })


@login_required
@require_http_methods(['GET', 'POST'])
def v_creartarea(request):
    form = TareaForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        nueva_tarea = form.save(commit=False)
        nueva_tarea.user = request.user
        nueva_tarea.save()
        return redirect('paginatareas')
    return render(request, 'creartarea.html', {'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def v_detalletarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, pk=tarea_id, user=request.user)
    form = TareaForm(request.POST if request.method == 'POST' else None, instance=tarea)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('paginatareas')
    return render(request, 'detalletarea.html', {'tarea': tarea, 'form': form})


@login_required
@require_POST
def v_completartarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, pk=tarea_id, user=request.user)
    if tarea.fecha_completada is None:
        tarea.fecha_completada = timezone.now()
        tarea.save()
    return redirect('paginatareas')


@login_required
@require_POST
def v_eliminartarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, pk=tarea_id, user=request.user)
    tarea.delete()
    return redirect('paginatareas')
