from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_GET
@require_GET

def nome_valido(request):
	nome = request.GET.get("nome", "")
	if not nome:
		raise ValueError("Nome ausente")
	return nome
	
def saudacao(request):
	try:
		nome = nome_valido(request)
	except ValueError:
		return JsonResponse({"erro": "nome_invalido"}, status=400)
	return JsonResponse({"mensagem": f"Olá, {nome}."})
	
