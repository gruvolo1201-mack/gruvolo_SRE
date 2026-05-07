# 08 - System Design: Pipeline com ClickHouse e Streamlit

## 1. Visão Geral da Arquitetura
Este documento descreve a arquitetura de ingestão, transformação e visualização de dados, utilizando **ClickHouse** para alta performance analítica (OLAP) e **Streamlit** para criação de dashboards interativos em Python.

## 2. Componentes Principais
- **Object Storage (AWS S3):** Bucket para armazenamento de arquivos brutos (`.csv` ou `.xlsx`). Funciona como o Data Lake na camada Raw.
- **Ingestão (Python + Cron):** Script Python hospedado em uma instância EC2. Executado uma vez ao dia via `cron` do Linux. Responsável por ler o arquivo do S3 e carregar os dados no ClickHouse.
- **Banco Analítico (ClickHouse):** Banco de dados colunar autogerenciado em EC2. Otimizado para consultas analíticas rápidas.
- **Transformação (In-Database):** As alterações nos dados (agregações, limpezas) ocorrerão dentro do ClickHouse utilizando *Materialized Views* ou *Dictionaries*, movendo os dados da camada Raw para a camada Refined.
- **Visualização (Streamlit):** Aplicação web em Python, hospedada em uma EC2, que consome as tabelas Refined do ClickHouse para exibição de indicadores ao usuário final.

## 3. Diagrama de Arquitetura (Mermaid)

```mermaid
graph TD
    A[S3 Bucket<br/>CSV / Excel] -->|Leitura Diária| B(Python Script<br/>Cron Job)
    B -->|Batch Insert| C[(ClickHouse<br/>Tabela Raw)]
    
    C -->|Materialized Views / SQL| D[(ClickHouse<br/>Tabela Refined)]
    
    D -->|Queries SQL| E[Streamlit App<br/>Dashboard]
    User((Usuário)) -->|HTTP/HTTPS| E

    subgraph AWS Learner Lab
        A
        subgraph EC2 - Workers
            B
        end
        subgraph EC2 - Analytics
            C
            D
        end
        subgraph EC2 - Frontend
            E
        end
    end
```

## 4. Fluxo de Execução
1. **Upload:** O arquivo diário de pedidos é salvo no S3.
2. **Gatilho:** O `cron` dispara o script de ingestão Python no horário programado.
3. **ETL:** O Python faz o download/leitura stream do objeto no S3, realiza validações básicas de schema e executa um `INSERT` massivo no ClickHouse.
4. **Transformação:** O ClickHouse, de forma assíncrona ou no momento da inserção (via *Materialized Views*), processa as alterações de negócio necessárias.
5. **Acesso:** O usuário acessa a porta do Streamlit no navegador. O Streamlit emite queries ultra-rápidas contra o ClickHouse e renderiza os gráficos.

## 5. Avaliação de Riscos (Learner Lab)
- **Risco 1 - Memória (OOM):** ClickHouse é agressivo no uso de memória para ganho de performance. Em instâncias `t2.micro` ou `t2.small` do Lab, operações massivas podem causar Out-Of-Memory.
- **Risco 2 - Persistência Autogerenciada:** Como não há serviço gerenciado (RDS) para ClickHouse no Lab, os dados ficam no volume EBS da EC2. Se a EC2 for terminada, os dados são perdidos se o volume não estiver bem configurado.
- **Risco 3 - Segurança da EC2 (Streamlit):** Expor a aplicação Streamlit publicamente exigirá regras estritas de Security Group para não expor a porta HTTP a qualquer IP não autorizado.

## 6. Premissas e Ambiguidades
- **Ambiguidade 1:** Como o Streamlit não tem sistema nativo robusto de autenticação, precisaremos definir se a aplicação ficará aberta, atrás de um proxy reverso com Basic Auth, ou usando bibliotecas de terceiros.
- **Ambiguidade 2:** O arquivo Excel requer bibliotecas específicas (ex: `pandas` com `openpyxl`). Será que o volume do arquivo Excel cabe na RAM do script de ingestão antes de ser mandado para o ClickHouse?
