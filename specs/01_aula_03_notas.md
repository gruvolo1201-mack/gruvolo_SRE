# Aula 03: Modelagem da Arquitetura, SRE e Engenharia de Requisitos

Este documento resume os principais conceitos abordados nos slides da Aula 03, focando em Requisitos, Confiabilidade (SRE) e Modelagem de Arquitetura.

## 1. Requisitos Funcionais (RF)
Descrevem **o que** o sistema deve fazer.
- **Anatomia:** ID (RF-NN), descrição via sintaxe controlada (EARS), atores, pré/pós-condições e critérios de aceitação (Gherkin).
- **Sintaxe EARS:**
    - **Ubíquo:** O sistema deve...
    - **Estado:** Enquanto <estado>...
    - **Evento:** Quando <gatilho>...
    - **Opcional:** Onde <feature>...
    - **Indesejado:** Se <condição>...

## 2. Requisitos Não Funcionais (RNF)
Definem a **qualidade** e restrições (mensuráveis).
- **ISO/IEC 25010:** Abrange adequação funcional, eficiência, confiabilidade, segurança, manutenibilidade, etc.
- **Métricas SRE:**
    - **SLI (Service Level Indicator):** Métrica real (ex: uptime).
    - **SLO (Service Level Objective):** Meta interna (ex: 99.9%).
    - **SLA (Service Level Agreement):** Contrato jurídico (sempre < SLO).
    - **Error Budget:** Margem de erro (1 - SLO).

## 3. Matriz de Rastreabilidade (RTM)
Liga Requisitos -> Componentes da Arquitetura -> Casos de Teste, garantindo que tudo o que foi solicitado seja implementado e validado.

## 4. Arquitetura e Modelagem
- **RM-ODP (5 Visões):** Enterprise (negócio), Information (dados), Computational (serviços), Engineering (distribuição) e Technology (tecnologias).
- **FMEA (Failure Mode and Effects Analysis):** Identificação preventiva de falhas e cálculo de RPN (Severidade x Ocorrência x Detecção).

## 5. Estratégia de Testes e Segurança
- **Testes de Performance:** Load (carga típica), Soak (longa duração/memory leak), Spike (picos rápidos) e Stress (limite).
- **Segurança (STRIDE):** Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege.

## 6. Exemplo de System Design (Pipeline Olist)
- **Ingestão:** Python/EC2.
- **Storage:** S3 (Raw/Refined) e Postgres (Analítico).
- **Observabilidade:** Grafana, CloudWatch.
- **Segurança:** AWS Systems Manager (SSM) para segredos.
