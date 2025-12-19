from rest_framework import serializers
from .models import Samochod, HistoriaWypozyczen

class SamochodSerializer(serializers.ModelSerializer):
    oddzial = serializers.StringRelatedField()

    class Meta:
        model = Samochod
        fields = '__all__'


class HistoriaWypozyczenSerializer(serializers.ModelSerializer):
    samochod = serializers.StringRelatedField()
    oddzial = serializers.SerializerMethodField()
    user = serializers.StringRelatedField()

    class Meta:
        model = HistoriaWypozyczen
        fields = ['id', 'samochod', 'oddzial', 'user', 'data_start', 'data_koniec', 'czas_sekundy']

    def get_oddzial(self, obj):
        return str(obj.samochod.oddzial)

class WypozyczenieSerializer(serializers.Serializer):
    samochod_id = serializers.IntegerField()
    czas_sekundy = serializers.IntegerField()