from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta
from django.contrib.auth.models import User
from decimal import Decimal

# Create your models here.

class Oddzial(models.Model):
    miasto = models.CharField(max_length=50)
    adres = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.miasto} – {self.adres}"

    def liczba_samochodow(self):
        return self.samochod_set.count()

    class Meta:
        unique_together = ('miasto', 'adres')
        verbose_name = "Oddział"
        verbose_name_plural = "Oddziały"

class Samochod(models.Model):
    STATUSY = [
        ('dostepny', 'Dostępny'),
        ('wypozyczony', 'Wypożyczony'),
        ('serwis', 'Sprzątanie / kontrola'),
    ]

    marka = models.CharField(max_length=25)
    model = models.CharField(max_length=50)
    rok = models.IntegerField()
    oddzial = models.ForeignKey(Oddzial, on_delete=models.CASCADE, null=True)
    cena_za_minute = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('1.50'))

    status = models.CharField(
        max_length=20,
        choices=STATUSY,
        default='dostepny'
    )

    wypozyczony_do = models.DateTimeField(null=True, blank=True)
    serwis_do = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.marka} {self.model}"

    class Meta:
        verbose_name = "Samochód"
        verbose_name_plural = "Samochody"

    def clean(self):
        if self.rok < 1800 or self.rok > timezone.now().year:
            raise ValidationError("Nieprawidłowy rok produkcji")

    def wypozycz(self, czas_sekundy, user=None):
        if self.status != 'dostepny':
            raise ValidationError("Samochód nie jest dostępny")

        if czas_sekundy not in [30, 60, 120]:
            raise ValidationError("Nieprawidłowy czas wypożyczenia")

        self.status = 'wypozyczony'
        self.wypozyczony_do = timezone.now() + timedelta(seconds=czas_sekundy)
        self.save()

        HistoriaWypozyczen.objects.create(
            samochod=self,
            user=user,
            data_start=timezone.now(),
            czas_sekundy=czas_sekundy
        )

    def zakoncz_wypozyczenie(self):
        historia = HistoriaWypozyczen.objects.filter(
            samochod=self,
            data_koniec__isnull=True
        ).first()

        if not historia:
            return

        historia.data_koniec = timezone.now()
        historia.save()

        minuty = Decimal(historia.czas_sekundy) / Decimal(60)
        kwota = minuty * self.cena_za_minute

        Platnosc.objects.create(
            user=historia.user,
            samochod=self,
            kwota=kwota
        )

        self.status = 'dostepny'
        self.save()

    def aktualizuj_status(self):
        teraz = timezone.now()

        if (
                self.status == 'wypozyczony'
                and self.wypozyczony_do is not None
                and self.wypozyczony_do <= teraz
        ):
            self.zakoncz_wypozyczenie()

        if (
                self.status == 'serwis'
                and self.serwis_do is not None
                and self.serwis_do <= teraz
        ):
            self.status = 'dostepny'
            self.serwis_do = None
            self.save()

class HistoriaWypozyczen(models.Model):
    samochod = models.ForeignKey(Samochod, on_delete=models.CASCADE)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    data_start = models.DateTimeField()
    data_koniec = models.DateTimeField(null=True, blank=True)
    czas_sekundy = models.IntegerField()

    def __str__(self):
        if self.user:
            return f"{self.samochod} – {self.user.username}"
        return f"{self.samochod} – ADMIN"

    class Meta:
        verbose_name = "HistoriaWypozyczen"
        verbose_name_plural = "HistoriaWypozyczen"



class Klient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telefon = models.CharField(max_length=20)

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = "Klient"
        verbose_name_plural = "Klienci"


class Platnosc(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    samochod = models.ForeignKey(Samochod, on_delete=models.CASCADE)
    kwota = models.DecimalField(max_digits=8, decimal_places=2)
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} – {self.samochod} – {self.kwota} zł"

    class Meta:
        verbose_name = "Platnosc"
        verbose_name_plural = "Platnosci"