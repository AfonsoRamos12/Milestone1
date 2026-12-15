from django.db import models


class MensagemBruta(models.Model):
    topico = models.CharField(max_length=255)
    received_at_local = models.DateTimeField()
    payload_bruto = models.JSONField()


class Observacao(models.Model):
    device_id = models.CharField(max_length=100, db_index=True)
    received_at = models.DateTimeField(db_index=True)
    measured_at = models.DateTimeField(null=True, blank=True)
    quantity = models.CharField(max_length=50, db_index=True)
    unit = models.CharField(max_length=20)
    value = models.FloatField(null=True, blank=True)
    quality = models.CharField(max_length=20)
    event_key = models.CharField(max_length=255, unique=True)  # garante idempotência
    source_kind = models.CharField(max_length=20)
    acquisition_mode = models.CharField(max_length=20)


    class Meta:
        indexes = [
            models.Index(fields=["device_id", "received_at"]),
            models.Index(fields=["device_id", "quantity", "received_at"]),
        ]
