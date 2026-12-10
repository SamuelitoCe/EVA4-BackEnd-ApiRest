from django.contrib import admin
from .models import Suscripcion, Plan, Compra, Pago

# Register your models here.
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ['id','usuario','gmail','fecha_nacimiento','telefono','medio_pago','plan','foto','fecha_inicio','fecha_caducidad','cuenta']

class PlanAdmin(admin.ModelAdmin):
    list_display = ['id','nombre','precio_mensual']

class CompraAdmin(admin.ModelAdmin):
    list_display = ['id','cliente','plan','meses','total','fecha']

class PagoAdmin(admin.ModelAdmin):
    list_display = ['id','compra','medio','monto']

admin.site.register(Suscripcion, SuscripcionAdmin)
admin.site.register(Plan, PlanAdmin)
admin.site.register(Compra, CompraAdmin)
admin.site.register(Pago, PagoAdmin)