# VEREDAS Governance Sandbox

Laboratorio publico de governanca tecnica do Sertao Digital.

## Objetivo

Homologar mecanismos de governanca autenticada, validacao
de candidatas versionadas e protecao contra reutilizacao
indevida de checks associados ao mesmo SHA.

## Referencia institucional

https://github.com/sertaodigitalorg/VEREDAS/issues/45

## Fluxo de desenvolvimento

feature/fix -> community -> integration -> main

## Ambiente

- Python 3.14
- GitHub App dedicado
- GitHub REST API
- JWT RS256
- Installation Access Token
- Evidencias assinadas com Ed25519 (integracao planejada)

## Seguranca

- Dados exclusivamente sinteticos.
- Credenciais armazenadas fora do repositorio.
- Tokens temporarios e restritos ao sandbox.
- Nenhuma alteracao nos repositorios oficiais.
- Nenhuma autorizacao de merge baseada em checks experimentais.

## Homologacao

- TDG-02C: autenticacao inicial PASS (AUTH-01 a AUTH-08).
- TDG-02D: publicacao autenticada de checks em andamento.
- TDG-02: PARTIAL.

## Instalacao local

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Teste de autenticacao

    .\.venv\Scripts\python.exe src/github_app_auth.py

A execucao exige uma instalacao autorizada do GitHub App
e uma chave privada provisionada separadamente.
Nunca versione credenciais.
