from rest_framework import serializers
from .models import Observacao, MensagemBruta


class ObservacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Observacao
        fields = "__all__"


class MensagemBrutaSerializer(serializers.ModelSerializer):
    class Meta:
        model = MensagemBruta
        fields = "__all__"
from django.db.models import Avg, Min, Max, Count
from django.db.models.functions import TruncHour, TruncMinute
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Observacao
from .serializers import ObservacaoSerializer


class ObservacaoListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Observacao.objects.all().order_by("-received_at")

        device_id = request.query_params.get("device_id")
        quantity = request.query_params.get("quantity")
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        if device_id:
            qs = qs.filter(device_id=device_id)
        if quantity:
            qs = qs.filter(quantity=quantity)
        if start and end:
            qs = qs.filter(received_at__range=[start, end])

        return Response(ObservacaoSerializer(qs, many=True).data)


class UltimaObservacaoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, device_id):
        qs = Observacao.objects.filter(device_id=device_id).order_by("-received_at")
        quantity = request.query_params.get("quantity")
        if quantity:
            qs = qs.filter(quantity=quantity)
        ultima = qs.first()
        if not ultima:
            return Response({"detail": "Sem observacoes."}, status=404)
        return Response(ObservacaoSerializer(ultima).data)


class AgregacaoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Observacao.objects.all()
        device_id = request.query_params.get("device_id")
        quantity = request.query_params.get("quantity")
        window = request.query_params.get("window", "hour")

        if device_id:
            qs = qs.filter(device_id=device_id)
        if quantity:
            qs = qs.filter(quantity=quantity)

        trunc = TruncHour("received_at") if window == "hour" else TruncMinute("received_at")

        agg = (
            qs.annotate(janela=trunc)
            .values("janela")
            .annotate(
                media=Avg("value"),
                minimo=Min("value"),
                maximo=Max("value"),
                total=Count("id"),
            )
            .order_by("janela")
        )
        return Response(list(agg))

