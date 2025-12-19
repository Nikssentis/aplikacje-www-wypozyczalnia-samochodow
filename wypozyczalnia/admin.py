from django.contrib import admin

# Register your models here.

from .models import Samochod, Oddzial, HistoriaWypozyczen, Klient, Platnosc

@admin.register(Oddzial)
class OddzialAdmin(admin.ModelAdmin):
    list_display = ('miasto', 'adres', 'liczba_samochodow')

@admin.register(Samochod)
class SamochodAdmin(admin.ModelAdmin):
    list_filter = ('oddzial', 'status')
    list_display = ('marka', 'model', 'rok', 'oddzial', 'status')

@admin.register(HistoriaWypozyczen)
class HistoriaWypozyczenAdmin(admin.ModelAdmin):
    list_display = (
        'samochod',
        'oddzial',
        'user',
        'czas_sekundy',
        'kwota',
        'data_start',
        'data_koniec',
    )

    def oddzial(self, obj):
        return obj.samochod.oddzial

    def kwota(self, obj):
        from .models import Platnosc
        platnosc = Platnosc.objects.filter(
            samochod=obj.samochod,
            user=obj.user,
            data__gte=obj.data_start
        ).first()
        return platnosc.kwota if platnosc else '-'

    oddzial.short_description = 'Oddział'
    kwota.short_description = 'Kwota (zł)'

@admin.register(Platnosc)
class PlatnoscAdmin(admin.ModelAdmin):
    list_display = ('user', 'kwota', 'data')
    list_filter = ('user',)


@admin.register(Klient)
class KlientAdmin(admin.ModelAdmin):
    list_display = ('user', 'telefon')