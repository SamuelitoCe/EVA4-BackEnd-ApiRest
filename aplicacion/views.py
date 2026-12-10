from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum
from datetime import date, timedelta
from .models import Suscripcion, Plan, Compra, Pago
from .forms import SuscripcionForm, RegistroForm, CompraForm, validar, validar_registro, validar_compra
from .serializer import SuscripcionSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser

# Create your views here.
def inicio(request):
    planes = Plan.objects.all().order_by('precio_mensual')
    return render(request, "paginas/inicio.html",{"planes": planes})

def registro(request):
    errores = {}
    if request.method == "POST":
        formulario = RegistroForm(request.POST,request.FILES)
        if formulario.is_valid():
            datos = formulario.cleaned_data
            errores = validar_registro(datos)
            if len (errores) == 0:
                cuenta = User.objects.create_user(username=datos['usuario'],email=datos['gmail'],password=datos['contrasena'])
                hoy = date.today()
                formulario.instance.cuenta = cuenta
                formulario.instance.plan = Plan.objects.get(nombre='Gratis')
                formulario.instance.fecha_inicio = hoy
                formulario.instance.fecha_caducidad = hoy + timedelta(days=30)
                formulario.save()
                return redirect('login')
    else:
        formulario = RegistroForm()
    return render(request, "registration/registro.html", {"formulario": formulario, "errores": errores})

@login_required
def contratar(request):
    clientes = Suscripcion.objects.filter(cuenta=request.user)
    if len (clientes) == 0:
        return redirect('inicio')
    cliente = clientes[0]
    errores = {}
    if request.method == "POST":
        formulario = CompraForm(request.POST)
        if formulario.is_valid():
            datos = formulario.cleaned_data
            errores = validar_compra(datos, cliente)
            if len(errores) == 0:
                hoy = date.today()
                formulario.instance.cliente = cliente
                formulario.instance.total = datos['plan'].precio_mensual * datos['meses']
                formulario.instance.fecha = hoy
                compra = formulario.save()
                Pago.objects.create(compra=compra, medio=datos['medio'], monto=compra.total)
                if cliente.fecha_caducidad > hoy:
                    desde = cliente.fecha_caducidad
                else:
                    desde = hoy
                cliente.plan = datos['plan']
                cliente.medio_pago = datos['medio']
                cliente.fecha_caducidad = desde + timedelta(days=30 * datos['meses'])
                cliente.save()
                request.session['mensaje'] = 'Compra N° ' + str(compra.id) + ' realizada con éxito. '
                return redirect('mis_compras')
    else:
        formulario = CompraForm()
    planes = Plan.objects.all().order_by('precio_mensual')
    return render(request, "compras/contratar.html", {"formulario": formulario, "errores": errores, "cliente": cliente, "planes": planes})

@login_required
def mis_compras(request):
    clientes = Suscripcion.objects.filter(cuenta=request.user)
    if len(clientes) == 0:
        return redirect('inicio')
    cliente = clientes[0]
    compras = Compra.objects.filter(cliente=cliente).order_by('-id')
    gastado = compras.aggregate(Sum('total'))
    mensaje = request.session.get('mensaje','')
    request.session['mensaje'] = ''
    return render(request, "compras/mis_compras.html", {"cliente": cliente, "compras": compras, "gastado": gastado, "mensaje": mensaje, "hoy": date.today()})

@login_required
def suscriptores(request):
    if not request.user.is_staff:
        return redirect('inicio')
    suscripciones = Suscripcion.objects.all()
    hoy = date.today()
    return render(request, "suscripciones/index.html",{"suscripciones": suscripciones, "hoy": hoy})

@login_required
def crear(request):
    if not request.user.is_staff:
        return redirect('inicio')
    errores = {}
    if request.method == "POST":
        formulario = SuscripcionForm(request.POST, request.FILES)
        if formulario.is_valid():
            datos = formulario.cleaned_data
            errores = validar(datos)
            if len(errores) == 0:
                formulario.save()
                return redirect('suscriptores')
    else:
        formulario = SuscripcionForm()
    return render(request, "suscripciones/crear.html",{"formulario": formulario, "errores": errores})

@login_required
def editar(request, id):
    if not request.user.is_staff:
        return redirect('inicio')
    suscripcion = Suscripcion.objects.get(id=id)
    errores = {}
    if request.method == "POST":
        formulario = SuscripcionForm(request.POST, request.FILES, instance=suscripcion)
        if formulario.is_valid():
            datos = formulario.cleaned_data
            errores = validar(datos)
            if len(errores) == 0:
                formulario.save()
                return redirect('suscriptores')
    else:
        formulario = SuscripcionForm(instance=suscripcion)
    return render(request, "suscripciones/editar.html", {"formulario": formulario, "errores": errores})

@login_required
def eliminar(request, id):
    if not request.user.is_staff:
        return redirect('inicio')
    suscripcion = Suscripcion.objects.get(id=id)
    suscripcion.delete()
    return redirect('suscriptores')

@api_view(['GET', 'POST'])
@permission_classes([IsAdminUser])
def suscripcion_list(request):
    if request.method == 'GET':
        suscripciones = Suscripcion.objects.all()
        serializer = SuscripcionSerializer(suscripciones, many=True)
        return Response(serializer.data)
    if request.method == 'POST':
        serializer = SuscripcionSerializer(data=request.data)
        if serializer.is_valid():
            errores = validar(serializer.validated_data)
            if len (errores) == 0:
                serializer.save()
                return Response(serializer.data,status=status.HTTP_201_CREATED)
            return Response(errores, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','PUT','DELETE'])
@permission_classes([IsAdminUser])
def suscripcion_detail(request, pk):
    try:
        suscripcion = Suscripcion.objects.get(pk=pk)
    except Suscripcion.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    if request.method == 'GET':
        serializer = SuscripcionSerializer(suscripcion)
        return Response(serializer.data)
    if request.method == 'PUT':
        serializer = SuscripcionSerializer(suscripcion, data=request.data)
        if serializer.is_valid():
            errores = validar(serializer.validated_data)
            if len(errores) == 0:
                serializer.save()
                return Response(serializer.data)
            return Response(errores,status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'DELETE':
        suscripcion.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)