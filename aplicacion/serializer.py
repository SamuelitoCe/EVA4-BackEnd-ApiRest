from rest_framework import serializers
from .models import Suscripcion

class SuscripcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Suscripcion
        fields = ['id','usuario','gmail','fecha_nacimiento','telefono','medio_pago','plan','foto','fecha_inicio','fecha_caducidad']

