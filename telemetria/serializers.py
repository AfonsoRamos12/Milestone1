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

