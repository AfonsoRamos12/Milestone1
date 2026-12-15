from django.test import TestCase
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from telemetria.models import Observacao
from src.django_guard import DjangoIdempotencyGuard


class IdempotenciaTests(APITestCase):
    def test_duas_insercoes_mesmo_event_key_uma_observacao(self):
        guard = DjangoIdempotencyGuard()
        agora = timezone.now().isoformat()

        obs = {
            "device_id": "dev-test",
            "received_at": agora,
            "measured_at": agora,
            "quantity": "temperature",
            "unit": "C",
            "value": 23.5,
            "quality": "1",
            "event_key": "dev-test_1_temperature",
            "source_kind": "real",
            "acquisition_mode": "live",
        }

        r1 = guard.processar(obs)
        r2 = guard.processar(obs)

        self.assertEqual(r1, "Inserted")
        self.assertEqual(r2, "Existing")
        self.assertEqual(
            Observacao.objects.filter(event_key="dev-test_1_temperature").count(), 1
        )


class APIAuthTests(APITestCase):
    def test_sem_credenciais_rejeitado(self):
        resp = self.client.get("/api/observacoes/")
        self.assertIn(resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))


class APIFiltrosTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="tester", password="tester123")
        self.client.force_authenticate(user=self.user)

        base = timezone.now().replace(microsecond=0)
        self.t1 = base - timedelta(hours=2)
        self.t2 = base - timedelta(hours=1)
        self.t3 = base

        def criar(device, quantity, valor, when, key):
            return Observacao.objects.create(
                device_id=device,
                received_at=when,
                measured_at=when,
                quantity=quantity,
                unit="C" if quantity == "temperature" else "ppm",
                value=valor,
                quality="1",
                event_key=key,
                source_kind="real",
                acquisition_mode="live",
            )

        criar("dev-a", "temperature", 20.0, self.t1, "dev-a_1_temperature")
        criar("dev-a", "temperature", 22.0, self.t2, "dev-a_2_temperature")
        criar("dev-b", "temperature", 30.0, self.t1, "dev-b_1_temperature")

    def test_com_credenciais_200_e_filtros_device_intervalo(self):
        # Sem filtros -> 3
        resp = self.client.get("/api/observacoes/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 3)

        # Filtro por device_id
        resp = self.client.get("/api/observacoes/", {"device_id": "dev-a"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 2)

        # Filtro por device_id + intervalo temporal
        start = (self.t1 - timedelta(minutes=1)).isoformat()
        end = (self.t1 + timedelta(minutes=1)).isoformat()
        resp = self.client.get(
            "/api/observacoes/",
            {"device_id": "dev-a", "start": start, "end": end},
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["event_key"], "dev-a_1_temperature")


class AgregacaoTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="tester2", password="tester123")
        self.client.force_authenticate(user=self.user)

        base = timezone.now().replace(minute=0, second=0, microsecond=0)

        def criar(device, quantity, valor, when, key):
            return Observacao.objects.create(
                device_id=device,
                received_at=when,
                measured_at=when,
                quantity=quantity,
                unit="C" if quantity == "temperature" else "ppm",
                value=valor,
                quality="1",
                event_key=key,
                source_kind="real",
                acquisition_mode="live",
            )

        # Duas leituras na mesma hora -> media 15, total 2
        criar("dev-agg", "temperature", 10.0, base + timedelta(minutes=5), "dev-agg_1_temperature")
        criar("dev-agg", "temperature", 20.0, base + timedelta(minutes=35), "dev-agg_2_temperature")
        # Uma leitura na hora seguinte -> media 30, total 1
        criar("dev-agg", "temperature", 30.0, base + timedelta(hours=1, minutes=10), "dev-agg_3_temperature")

    def test_agregacao_window_hour(self):
        resp = self.client.get(
            "/api/agregacao/",
            {"device_id": "dev-agg", "quantity": "temperature", "window": "hour"},
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        buckets = resp.data

        self.assertEqual(len(buckets), 2)
        totals = sorted(b["total"] for b in buckets)
        self.assertEqual(totals, [1, 2])

        # Verifica a média da janela com 2 leituras (10 e 20 -> 15)
        bucket_2 = next(b for b in buckets if b["total"] == 2)
        self.assertAlmostEqual(bucket_2["media"], 15.0, places=6)
        self.assertAlmostEqual(bucket_2["minimo"], 10.0, places=6)
        self.assertAlmostEqual(bucket_2["maximo"], 20.0, places=6)




