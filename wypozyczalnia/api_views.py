from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from django.db.models import Count, Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import Samochod, HistoriaWypozyczen, Platnosc
from .serializers import SamochodSerializer, HistoriaWypozyczenSerializer, WypozyczenieSerializer
from django.utils import timezone


@api_view(['GET'])
def api_samochody(request):
    samochody = Samochod.objects.all()
    serializer = SamochodSerializer(samochody, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_historia(request):
    historia = HistoriaWypozyczen.objects.all()
    serializer = HistoriaWypozyczenSerializer(historia, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_wypozycz(request):
    serializer = WypozyczenieSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    samochod_id = serializer.validated_data['samochod_id']
    czas = serializer.validated_data['czas_sekundy']

    samochod = get_object_or_404(Samochod, id=samochod_id)

    try:
        samochod.wypozycz(czas_sekundy=czas, user=request.user)
    except ValidationError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        {"status": "wypozyczono"},
        status=status.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def statystyki(request):
    liczba_wypozyczen = HistoriaWypozyczen.objects.count()

    laczny_przychod = Platnosc.objects.aggregate(
        suma=Sum('kwota')
    )['suma'] or 0

    aktywne = HistoriaWypozyczen.objects.filter(
        data_koniec__isnull=True
    ).count()

    najczestsze = (
        HistoriaWypozyczen.objects
        .values('samochod__marka', 'samochod__model')
        .annotate(ilosc=Count('id'))
        .order_by('-ilosc')
        .first()
    )

    return Response({
        "liczba_wypozyczen": liczba_wypozyczen,
        "laczny_przychod": laczny_przychod,
        "aktywne_wypozyczenia": aktywne,
        "najczesciej_wypozyczane_auto": najczestsze
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_moje_wypozyczenia(request):
    historia = HistoriaWypozyczen.objects.filter(user=request.user)
    serializer = HistoriaWypozyczenSerializer(historia, many=True)
    return Response(serializer.data)