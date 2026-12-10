from django import forms
from datetime import date
from django.contrib.auth.models import User
from .models import Suscripcion, Compra

class SuscripcionForm(forms.ModelForm):
    class Meta:
        model = Suscripcion
        fields = ['usuario','gmail','fecha_nacimiento','telefono','medio_pago','plan','foto','fecha_inicio','fecha_caducidad']

class RegistroForm(forms.ModelForm):
    contrasena = forms.CharField(widget=forms.PasswordInput(),label='Contraseña')
    confirmar = forms.CharField(widget=forms.PasswordInput(),label='Repetir contraseña')
    class Meta:
        model = Suscripcion
        fields = ['usuario','gmail','fecha_nacimiento','telefono','foto']

class CompraForm(forms.ModelForm):
    meses = forms.IntegerField(min_value=1, max_value=12, label='Meses')
    medio = forms.ChoiceField(choices=Suscripcion.MEDIOS_PAGO, label='Medio de pago')
    class Meta:
        model = Compra 
        fields = ['plan', 'meses']

def validar_cliente(datos):
    errores = {}
    hoy = date.today()
    if not datos['gmail'].lower().endswith('@gmail.com'):
        errores['gmail'] = 'El correo debe terminar en @gmail.com.'
    if datos['fecha_nacimiento'] > date(hoy.year - 18, hoy.month, hoy.day):
        errores['fecha_nacimiento'] = 'Debes tener al menos 18 años.'
    if len(datos['telefono']) != 12 or not datos['telefono'].startswith('+569') or not datos['telefono'][4:].isdigit():
        errores['telefono'] = 'El teléfono debe tener +569 seguido de 8 dígitos.'
    nombre = datos['foto'].name.lower()
    if not (nombre.endswith('.jpg') or nombre.endswith('.png')) or datos['foto'].size > 2 * 1024 * 1024:
        errores['foto'] = 'La foto debe ser jpg o png de máximo 2 MB.'
    return errores

def validar(datos):
    errores = validar_cliente(datos)
    if datos['plan'].precio_mensual > 0 and datos.get('medio_pago', '') == '':
        errores['medio_pago'] = 'Los planes pagados requieren un medio de pago.'
    if datos['fecha_caducidad'] <= datos['fecha_inicio']:
        errores['fecha_caducidad'] = 'La caducidad debe ser posterior a la fecha de inicio.'
    return errores

def validar_registro(datos):
    errores = validar_cliente(datos)
    if User.objects.filter(username=datos['usuario']):
        errores['usuario'] = 'Ese nombre de usuario ya está en uso.'
    if len(datos['contrasena']) < 8:
        errores['contrasena'] = 'La contraseña debe tener al menos 8 caracteres.'
    if datos['contrasena'] != datos['confirmar']:
        errores['confirmar'] = 'Las contraseñas no coinciden.'
    return errores

def validar_compra(datos, cliente):
    errores = {}
    hoy = date.today()
    if datos['plan'].precio_mensual == 0:
        errores['plan'] = 'El plan Gratis no se compra: elija Plus o Pro.'
    elif cliente.fecha_caducidad > hoy and cliente.plan.precio_mensual > 0 and datos['plan'] != cliente.plan:
        errores['plan'] = 'Tu plan ' + cliente.plan.nombre + ' sigue vigente: puedes renovarlo o cambiarte cuando esté vencida.'
    return errores

