from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
from django.db.models import Sum

# Create your views here.
from .models import Samochod, Oddzial, HistoriaWypozyczen, Platnosc, Klient

def lista_samochodow(request):
    oddzial_id = request.GET.get('oddzial')

    samochody = Samochod.objects.all()
    oddzialy = Oddzial.objects.all()

    if oddzial_id:
        samochody = samochody.filter(oddzial_id=oddzial_id)

    for s in samochody:
        s.aktualizuj_status()

    return render(
        request,
        'wypozyczalnia/lista_samochodow.html',
        {
            'samochody': samochody,
            'oddzialy': oddzialy,
            'wybrany_oddzial': oddzial_id,
        }
    )

@login_required
@require_POST
def zmien_status(request, id):
    samochod = get_object_or_404(Samochod, id=id)

    try:
        czas = int(request.POST.get('czas', 60))
        samochod.wypozycz(
            czas_sekundy=czas,
            user=request.user
        )
    except (ValueError, ValidationError):
        pass

    return redirect('lista')

def lista_dostepnych(request):
    samochody = Samochod.objects.filter(status='dostepny')
    return render(
        request,
        'wypozyczalnia/lista_samochodow.html',
        {'samochody': samochody}
    )

@login_required
def moje_wypozyczenia(request):
    try:
        klient = Klient.objects.get(user=request.user)
    except Klient.DoesNotExist:
        return redirect('/samochody/')

    wypozyczenia = HistoriaWypozyczen.objects.filter(
        user=request.user
    ).order_by('-data_start')

    platnosci = Platnosc.objects.filter(user=request.user)

    suma = platnosci.aggregate(
        total=Sum('kwota')
    )['total'] or 0

    return render(
        request,
        'wypozyczalnia/moje_wypozyczenia.html',
        {
            'wypozyczenia': wypozyczenia,
            'platnosci': platnosci,
            'suma': suma
        }
    )

@staff_member_required
def historia_wypozyczen(request):
    historia = HistoriaWypozyczen.objects.order_by('-data_start')
    platnosci = Platnosc.objects.all()

    return render(
        request,
        'wypozyczalnia/historia.html',
        {
            'historia': historia,
            'platnosci': platnosci
        }
    )