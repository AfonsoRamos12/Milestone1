from datetime import datetime, timezone
from django.db import IntegrityError, transaction
from telemetria.models import Observacao




def _parse_dt(valor):
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor
    # Trata ISO strings com 'Z' em versões antigas do Python
    if isinstance(valor, str):
        return datetime.fromisoformat(valor.replace("Z", "+00:00"))
    return valor




class DjangoIdempotencyGuard:
    def processar(self, observacao: dict) -> str:
        dados = dict(observacao)
        dados["received_at"] = _parse_dt(dados.get("received_at")) or datetime.now(timezone.utc)
        dados["measured_at"] = _parse_dt(dados.get("measured_at"))


        # Remove campos que não pertencem ao modelo (se existirem)
        campos_modelo = {
            "device_id", "received_at", "measured_at", "quantity", "unit",
            "value", "quality", "event_key", "source_kind", "acquisition_mode",
        }
        dados = {k: v for k, v in dados.items() if k in campos_modelo}


        try:
            with transaction.atomic():
                _, created = Observacao.objects.get_or_create(
                    event_key=dados["event_key"],
                    defaults=dados,
                )
            return "Inserted" if created else "Existing"
        except IntegrityError:
            return "Existing"




