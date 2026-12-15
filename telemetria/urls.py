from django.urls import path
from .views import ObservacaoListView, UltimaObservacaoView, AgregacaoView

urlpatterns = [
    path("observacoes/", ObservacaoListView.as_view(), name="observacoes"),
    path("ultima/<str:device_id>/", UltimaObservacaoView.as_view(), name="ultima"),
    path("agregacao/", AgregacaoView.as_view(), name="agregacao"),
]


