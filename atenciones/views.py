from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.utils import timezone
from .models import Aprendiz, Atencion, Seguimiento, Usuario
from . import ia_service
from datetime import date
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


# ---------------------------------------------------------------------------
# Helpers de permisos
# ---------------------------------------------------------------------------

def _es_coordinador_o_admin(user):
    """El usuario puede ver todo pero no editar registros ajenos."""
    return user.rol in ('coordinador', 'admin') or user.is_superuser


def _puede_escribir_sobre_atencion(user, atencion):
    """
    Retorna True si el usuario puede crear seguimientos o editar esa atención.
    - Profesional: solo sus propias atenciones.
    - Coordinador/Admin/Superuser: cualquier atención.
    """
    if _es_coordinador_o_admin(user):
        return True
    return atencion.profesional == user


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Usuario o contraseña incorrectos')
    return render(request, 'registration/login.html')


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------

@login_required
def home(request):
    total_aprendices = Aprendiz.objects.count()
    total_atenciones = Atencion.objects.count()
    mis_atenciones_count = (
        total_atenciones if _es_coordinador_o_admin(request.user)
        else Atencion.objects.filter(profesional=request.user).count()
    )
    context = {
        'total_aprendices': total_aprendices,
        'total_atenciones': total_atenciones,
        'mis_atenciones': mis_atenciones_count,
        'usuario': request.user,
    }
    return render(request, 'atenciones/home.html', context)


# ---------------------------------------------------------------------------
# Aprendices
# ---------------------------------------------------------------------------

@login_required
def lista_aprendices(request):
    q = request.GET.get('q', '').strip()
    qs = Aprendiz.objects.all().order_by('nombre')
    if q:
        qs = qs.filter(
            Q(documento__icontains=q) | Q(nombre__icontains=q) | Q(ficha__icontains=q)
        )
    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'atenciones/lista_aprendices.html', {
        'page_obj': page_obj,
        'q': q,
    })


@login_required
def crear_aprendiz(request):
    if request.method == 'POST':
        documento = request.POST.get('documento', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        ficha = request.POST.get('ficha', '').strip()
        programa = request.POST.get('programa', '').strip()

        if not documento or not nombre:
            messages.error(request, 'Documento y nombre son obligatorios')
        elif Aprendiz.objects.filter(documento=documento).exists():
            messages.error(request, 'Ya existe un aprendiz con ese número de documento')
        else:
            Aprendiz.objects.create(
                documento=documento,
                nombre=nombre,
                ficha=ficha,
                programa=programa,
            )
            messages.success(request, 'Aprendiz registrado correctamente')
            return redirect('lista_aprendices')
    return render(request, 'atenciones/crear_aprendiz.html')


@login_required
def detalle_aprendiz(request, pk):
    aprendiz = get_object_or_404(Aprendiz, pk=pk)
    atenciones = aprendiz.atenciones.all().prefetch_related('seguimientos')
    total_seguimientos = sum(a.seguimientos.count() for a in atenciones)
    return render(request, 'atenciones/detalle_aprendiz.html', {
        'aprendiz': aprendiz,
        'atenciones': atenciones,
        'total_seguimientos': total_seguimientos,
        'puede_crear_atencion': True,
    })


# ---------------------------------------------------------------------------
# Atenciones
# ---------------------------------------------------------------------------

@login_required
def crear_atencion(request, aprendiz_id=None):
    aprendiz_preseleccionado = None
    if aprendiz_id:
        aprendiz_preseleccionado = get_object_or_404(Aprendiz, pk=aprendiz_id)

    hoy = date.today()

    if request.method == 'POST':
        aprendiz_pk = request.POST.get('aprendiz_id')
        fecha_str = request.POST.get('fecha', '').strip()
        motivo = request.POST.get('motivo', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()

        # --- Validación de campos obligatorios ---
        if not all([aprendiz_pk, fecha_str, motivo, observaciones]):
            messages.error(request, 'Todos los campos son obligatorios')
        else:
            # --- Validación: fecha no puede ser futura ---
            try:
                fecha = date.fromisoformat(fecha_str)
            except ValueError:
                messages.error(request, 'La fecha ingresada no es válida')
                fecha = None

            if fecha and fecha > hoy:
                messages.error(
                    request,
                    f'La fecha de la atención no puede ser futura. '
                    f'La fecha máxima permitida es {hoy.strftime("%d/%m/%Y")}.'
                )
                fecha = None

            if fecha:
                aprendiz_obj = get_object_or_404(Aprendiz, pk=aprendiz_pk)
                Atencion.objects.create(
                    aprendiz=aprendiz_obj,
                    profesional=request.user,
                    fecha=fecha,
                    motivo=motivo,
                    observaciones=observaciones,
                )
                messages.success(request, 'Atención registrada correctamente')
                return redirect('detalle_aprendiz', pk=aprendiz_obj.pk)

    aprendices = Aprendiz.objects.all().order_by('nombre')
    return render(request, 'atenciones/crear_atencion.html', {
        'aprendices': aprendices,
        'aprendiz_preseleccionado': aprendiz_preseleccionado,
        'hoy': hoy.isoformat(),
    })


# ---------------------------------------------------------------------------
# Seguimientos
# ---------------------------------------------------------------------------

@login_required
def crear_seguimiento(request, atencion_id):
    atencion = get_object_or_404(Atencion, pk=atencion_id)

    # --- Control de permisos ---
    if not _puede_escribir_sobre_atencion(request.user, atencion):
        messages.error(
            request,
            'Solo puedes agregar seguimientos a tus propias atenciones.'
        )
        return redirect('detalle_aprendiz', pk=atencion.aprendiz.pk)

    hoy = date.today()
    fecha_min = atencion.fecha  # el seguimiento no puede ser anterior a la atención

    if request.method == 'POST':
        fecha_str = request.POST.get('fecha', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()

        # --- Validación de campos obligatorios ---
        if not fecha_str or not observaciones:
            messages.error(request, 'Fecha y observaciones son obligatorios')
        else:
            # --- Validación: fecha no puede ser futura ---
            try:
                fecha = date.fromisoformat(fecha_str)
            except ValueError:
                messages.error(request, 'La fecha ingresada no es válida')
                fecha = None

            if fecha and fecha > hoy:
                messages.error(
                    request,
                    f'La fecha del seguimiento no puede ser futura. '
                    f'La fecha máxima permitida es {hoy.strftime("%d/%m/%Y")}.'
                )
                fecha = None

            # --- Validación: fecha no puede ser anterior a la atención ---
            if fecha and fecha < fecha_min:
                messages.error(
                    request,
                    f'El seguimiento no puede tener fecha anterior a la atención '
                    f'({fecha_min.strftime("%d/%m/%Y")}).'
                )
                fecha = None

            if fecha:
                Seguimiento.objects.create(
                    atencion=atencion,
                    profesional=request.user,
                    fecha=fecha,
                    observaciones=observaciones,
                )
                messages.success(request, 'Seguimiento registrado correctamente')
                return redirect('detalle_aprendiz', pk=atencion.aprendiz.pk)

    return render(request, 'atenciones/crear_seguimiento.html', {
        'atencion': atencion,
        'hoy': hoy.isoformat(),
        'fecha_min': fecha_min.isoformat(),  # para el atributo min= del input
    })


# ---------------------------------------------------------------------------
# Listado de atenciones
# ---------------------------------------------------------------------------

@login_required
def mis_atenciones(request):
    if _es_coordinador_o_admin(request.user):
        qs    = Atencion.objects.all().select_related('aprendiz', 'profesional')
        titulo = 'Todas las atenciones'
    else:
        qs    = Atencion.objects.filter(profesional=request.user).select_related('aprendiz')
        titulo = 'Mis atenciones'

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'atenciones/mis_atenciones.html', {
        'page_obj': page_obj,
        'titulo':   titulo,
    })


# ---------------------------------------------------------------------------
# Dashboard (solo coordinador / admin)
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    if not _es_coordinador_o_admin(request.user):
        messages.warning(request, 'No tienes permiso para ver el dashboard.')
        return redirect('home')

    hoy = date.today()
    primer_dia_mes = hoy.replace(day=1)

    # --- Leer parámetros de filtro ---
    fecha_inicio_str = request.GET.get('fecha_inicio', '').strip()
    fecha_fin_str    = request.GET.get('fecha_fin',    '').strip()
    filtro_activo    = bool(fecha_inicio_str or fecha_fin_str)

    fecha_inicio = primer_dia_mes
    fecha_fin    = hoy

    if fecha_inicio_str:
        try:
            fecha_inicio = date.fromisoformat(fecha_inicio_str)
        except ValueError:
            messages.warning(request, 'Fecha de inicio inválida. Se usa el mes actual.')
            fecha_inicio = primer_dia_mes

    if fecha_fin_str:
        try:
            fecha_fin = date.fromisoformat(fecha_fin_str)
        except ValueError:
            messages.warning(request, 'Fecha de fin inválida. Se usa hoy.')
            fecha_fin = hoy

    # --- Validar rango ---
    if fecha_inicio > fecha_fin:
        messages.warning(
            request,
            f'La fecha de inicio ({fecha_inicio.strftime("%d/%m/%Y")}) no puede ser '
            f'posterior a la de fin ({fecha_fin.strftime("%d/%m/%Y")}). '
            'Se muestra el mes actual.'
        )
        fecha_inicio  = primer_dia_mes
        fecha_fin     = hoy
        filtro_activo = False

    # --- Atenciones en el periodo ---
    atenciones_periodo = Atencion.objects.filter(fecha__range=(fecha_inicio, fecha_fin))

    # --- Agrupación por profesional (periodo) ---
    por_profesional_qs = (
        atenciones_periodo
        .values('profesional__first_name', 'profesional__last_name', 'profesional__username')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    por_profesional = list(por_profesional_qs)

    # Calcular porcentaje de progreso relativo al máximo del periodo
    max_atenciones = por_profesional[0]['total'] if por_profesional else 1
    for p in por_profesional:
        p['porcentaje'] = round(p['total'] * 100 / max_atenciones)

    # --- Distribución por programa (periodo) ---
    por_programa = (
        atenciones_periodo
        .values('aprendiz__programa')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    por_programa = list(por_programa)
    max_programa = por_programa[0]['total'] if por_programa else 1
    for p in por_programa:
        p['porcentaje'] = round(p['total'] * 100 / max_programa)
        p['nombre'] = p['aprendiz__programa'] or 'Sin programa'

    # --- Tasa de atención: aprendices atendidos vs total ---
    total_aprendices = Aprendiz.objects.count()
    aprendices_atendidos = (
        atenciones_periodo
        .values('aprendiz')
        .distinct()
        .count()
    )
    tasa = round(aprendices_atendidos * 100 / total_aprendices) if total_aprendices else 0

    # --- Totales globales (sin filtro de periodo) ---
    total_atenciones_global  = Atencion.objects.count()
    total_seguimientos_global = Seguimiento.objects.count()

    context = {
        # Totales globales (tarjetas superiores)
        'total_aprendices':       total_aprendices,
        'total_atenciones':       total_atenciones_global,
        'total_seguimientos':     total_seguimientos_global,
        # Datos del periodo
        'por_profesional':        por_profesional,
        'por_programa':           por_programa,
        'atenciones_periodo':     atenciones_periodo.count(),
        'aprendices_atendidos':   aprendices_atendidos,
        'tasa_atencion':          tasa,
        # Filtro
        'fecha_inicio':           fecha_inicio.strftime('%d/%m/%Y'),
        'fecha_inicio_iso':       fecha_inicio.isoformat(),
        'fecha_fin':              fecha_fin.strftime('%d/%m/%Y'),
        'fecha_fin_iso':          fecha_fin.isoformat(),
        'hoy':                    hoy.isoformat(),
        'filtro_activo':          filtro_activo,
    }
    return render(request, 'atenciones/dashboard.html', context)


# ---------------------------------------------------------------------------
# Resumen de caso con IA
# ---------------------------------------------------------------------------

@login_required
def resumir_caso(request, pk):
    aprendiz = get_object_or_404(Aprendiz, pk=pk)

    # Recopilar todas las observaciones en orden cronológico
    atenciones = (
        aprendiz.atenciones
        .prefetch_related('seguimientos')
        .order_by('fecha', 'creado_en')
    )

    fragmentos = []
    for atencion in atenciones:
        fragmentos.append(
            f'[Atención {atencion.fecha} — {atencion.motivo}] {atencion.observaciones}'
        )
        for seg in atencion.seguimientos.order_by('fecha', 'creado_en'):
            fragmentos.append(
                f'[Seguimiento {seg.fecha}] {seg.observaciones}'
            )

    if not fragmentos:
        messages.info(
            request,
            f'{aprendiz.nombre} no tiene atenciones registradas. '
            'Registra al menos una atención para poder generar un resumen.'
        )
        return redirect('detalle_aprendiz', pk=pk)

    texto_completo = '\n\n'.join(fragmentos)
    resumen = ia_service.resumir(texto_completo)
    es_fallback = resumen.startswith('[Resumen automático]')

    # Renderizamos detalle_aprendiz con el resumen inyectado en el contexto
    atenciones_completas = aprendiz.atenciones.all().prefetch_related('seguimientos')
    return render(request, 'atenciones/detalle_aprendiz.html', {
        'aprendiz': aprendiz,
        'atenciones': atenciones_completas,
        'resumen': resumen,
        'resumen_es_fallback': es_fallback,
    })


# ---------------------------------------------------------------------------
# Exportación Excel (.xlsx)
# ---------------------------------------------------------------------------

def _xlsx_response(filename):
    """Devuelve un HttpResponse configurado para descarga de .xlsx."""
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def _apply_header_style(ws, headers, col_widths):
    """Escribe la fila de encabezados con fondo verde y texto blanco en negrita."""
    header_font = Font(bold=True, color='FFFFFF', size=11)
    header_fill = PatternFill('solid', fgColor='16A34A')
    header_align = Alignment(horizontal='center', vertical='center')

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align

    for col_idx, width in enumerate(col_widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = width

    ws.row_dimensions[1].height = 20


@login_required
def exportar_aprendices_xlsx(request):
    q  = request.GET.get('q', '').strip()
    qs = Aprendiz.objects.all().order_by('nombre')
    if q:
        qs = qs.filter(
            Q(documento__icontains=q) | Q(nombre__icontains=q) | Q(ficha__icontains=q)
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Aprendices'
    ws.freeze_panes = 'A2'  # fijar fila de encabezado

    headers    = ['Documento', 'Nombre', 'Ficha', 'Programa', 'Registrado en']
    col_widths = [18, 36, 14, 36, 16]
    _apply_header_style(ws, headers, col_widths)

    data_font  = Font(size=10)
    data_align = Alignment(vertical='center', wrap_text=False)

    for row_idx, a in enumerate(qs, start=2):
        row = [
            a.documento,
            a.nombre,
            a.ficha or '',
            a.programa or '',
            a.creado_en.strftime('%d/%m/%Y'),
        ]
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = data_font
            cell.alignment = data_align

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = _xlsx_response('aprendices.xlsx')
    response.write(buffer.read())
    return response


@login_required
def exportar_atenciones_xlsx(request):
    if _es_coordinador_o_admin(request.user):
        qs = Atencion.objects.all().select_related('aprendiz', 'profesional')
    else:
        qs = Atencion.objects.filter(profesional=request.user).select_related('aprendiz')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Atenciones'
    ws.freeze_panes = 'A2'

    headers    = ['Fecha', 'Aprendiz', 'Documento', 'Motivo', 'Observaciones', 'Profesional']
    col_widths = [14, 32, 16, 32, 60, 28]
    _apply_header_style(ws, headers, col_widths)

    data_font       = Font(size=10)
    data_align      = Alignment(vertical='top', wrap_text=True)
    data_align_left = Alignment(vertical='center', wrap_text=False)

    for row_idx, a in enumerate(qs, start=2):
        row = [
            a.fecha.strftime('%d/%m/%Y'),
            a.aprendiz.nombre,
            a.aprendiz.documento,
            a.motivo,
            a.observaciones,
            a.profesional.get_full_name() or a.profesional.username,
        ]
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = data_font
            # Observaciones con wrap, el resto alineado normal
            cell.alignment = data_align if col_idx == 5 else data_align_left

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = _xlsx_response('atenciones.xlsx')
    response.write(buffer.read())
    return response


