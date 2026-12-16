# Observatório Ambiental — M2 (Monitorização Integrada)

Projeto da unidade curricular **Laboratório de Programação** (ESTGOH — Licenciatura em Engenharia Informática).

Este repositório contém:
- **Consumidor MQTT** que recebe mensagens do The Things Stack (TTN), valida e normaliza observações e as persiste via Django ORM.
- **Aplicação Django + Django REST Framework** que expõe uma API autenticada de consulta, última observação e agregação temporal.
- **Testes automáticos** de idempotência, permissões, filtros e agregação.

---

## Requisitos

- Python 3.10+
- Conta/app no The Things Stack (TTN) com API Key válida
- (Opcional) Docker — apenas para M3

---

## 1. Criar e ativar o ambiente virtual

```bash
python -m venv .venv
source .venv/bin/activate
