from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Plan(models.Model):
    nombre = models.CharField(max_length=30, unique=True, verbose_name='Nombre')
    precio_mensual = models.IntegerField(verbose_name='Precio mensual')
    descripcion = models.TextField(verbose_name='Descripcion')

    def __str__(self):
        return self.nombre

class Suscripcion(models.Model):
    MEDIOS_PAGO = [
        ('credito','Tarjeta de credito'),
        ('debito','Tarjeta de debito'),
        ('paypal','PayPal'),
        ('transferencia','transferencia bancaria'),
    ]

    id = models.AutoField(primary_key=True)
    usuario = models.CharField(max_length=30, unique=True, verbose_name='Usuario')
    gmail = models.EmailField(max_length=100, unique=True, verbose_name='Gmail')
    fecha_nacimiento = models.DateField(verbose_name = 'Fecha de nacimiento')
    telefono = models.CharField(max_length=12, verbose_name= 'Teléfono')
    medio_pago = models.CharField(max_length=20, choices=MEDIOS_PAGO, blank=True, verbose_name='Medio de pago')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, verbose_name='Plan')
    foto = models.ImageField(upload_to='imagenes/', verbose_name='Foto de perfil')
    fecha_inicio = models.DateField(verbose_name='Fecha de inicio')
    fecha_caducidad = models.DateField(verbose_name='Fecha de caducidad')
    cuenta = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Cuenta')

    def __str__(self):
        fila = 'Usuario: ' + self.usuario + ' - ' + 'Plan ' + self.plan.nombre
        return fila

    def delete(self, using=None, keep_parents=False):
        if self.foto:
            self.foto.storage.delete(self.foto.name)
        super().delete()

class Compra(models.Model):
    cliente = models.ForeignKey(Suscripcion, on_delete=models.CASCADE, verbose_name='Cliente')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, verbose_name='Plan')
    meses = models.IntegerField(verbose_name='Meses')
    total = models.IntegerField(verbose_name='Total')
    fecha = models.DateField(verbose_name='Fecha')

    def __str__(self):
        return 'Compra ' + str(self.id) + ' - ' + self.cliente.usuario

class Pago(models.Model):
    compra = models.OneToOneField(Compra, on_delete=models.CASCADE, verbose_name='Compra')
    medio = models.CharField(max_length=20, choices=Suscripcion.MEDIOS_PAGO, verbose_name='Medio de pago')
    monto = models.IntegerField(verbose_name='Monto')

    def __str__(self):
        return 'Pago de la compra ' + str(self.compra.id)

