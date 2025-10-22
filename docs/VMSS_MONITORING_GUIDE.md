# Guia de Monitoramento VMSS (Virtual Machine Scale Sets)

Este guia explica como configurar e usar o sistema de monitoramento VMSS no Azure App Service para verificar a saúde dos servidores, métricas de CPU e memória, e validar portais.

## Índice

- [Visão Geral](#visão-geral)
- [Pré-requisitos](#pré-requisitos)
- [Arquitetura](#arquitetura)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso da API](#uso-da-api)
- [Deploy no Azure](#deploy-no-azure)
- [Monitoramento e Alertas](#monitoramento-e-alertas)
- [Exemplos Práticos](#exemplos-práticos)
- [Troubleshooting](#troubleshooting)

---

## Visão Geral

O sistema de monitoramento VMSS fornece:

✅ **Monitoramento de Instâncias VMSS**: Verifica estado de todas as VMs no Scale Set
✅ **Métricas de CPU e Memória**: Coleta e analisa uso de recursos em tempo real
✅ **Health Checks de Portais**: Valida disponibilidade de endpoints/URLs
✅ **Alertas Automáticos**: Notificações quando thresholds são excedidos
✅ **Integração com Application Insights**: Telemetria completa e dashboards
✅ **Auto-scaling**: Configuração automática baseada em métricas

---

## Pré-requisitos

### Azure Resources

- **Subscription Azure** ativa
- **Permissões necessárias**:
  - `Microsoft.Compute/virtualMachineScaleSets/read`
  - `Microsoft.Compute/virtualMachineScaleSets/virtualMachines/read`
  - `Microsoft.Insights/metrics/read`
  - `Microsoft.Network/loadBalancers/read`

### Dependências Python

```bash
pip install -r requirements.txt
```

Pacotes principais:
- `azure-mgmt-compute` - Gerenciamento de VMSS
- `azure-mgmt-monitor` - Coleta de métricas
- `azure-identity` - Autenticação
- `aiohttp` - Verificação de portais
- `fastapi` - API REST

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                     Azure App Service                        │
│  ┌────────────────────────────────────────────────────┐     │
│  │           FastAPI Application                      │     │
│  │  ┌──────────────────────────────────────────┐     │     │
│  │  │     VMSS Monitor Module                  │     │     │
│  │  │  - Health Status Verification            │     │     │
│  │  │  - CPU/Memory Metrics Collection         │     │     │
│  │  │  - Portal Health Checks                  │     │     │
│  │  └──────────────────────────────────────────┘     │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
                          │
                          ├── Azure Monitor API (Metrics)
                          ├── Azure Compute API (VMSS)
                          ├── Application Insights (Telemetry)
                          └── Portal URLs (Health Checks)
```

### Componentes

1. **VMSSMonitor** ([vmss_monitor.py](../src/backend/monitoring/vmss_monitor.py))
   - Classe principal para monitoramento
   - Coleta métricas de CPU e memória
   - Verifica status das instâncias
   - Valida portais externos

2. **FastAPI Endpoints** ([app_kernel.py](../src/backend/app_kernel.py))
   - `GET /api/monitoring/vmss/{resource_group}/{vmss_name}` - Health report completo
   - `GET /api/monitoring/portals` - Verificação de portais

3. **Bicep Infrastructure** ([vmss-monitoring.bicep](../infra/modules/vmss-monitoring.bicep))
   - VMSS com auto-scaling
   - Load Balancer
   - Alertas e Action Groups
   - Diagnostic Settings

---

## Instalação

### 1. Clone o Repositório

```bash
git clone <repository-url>
cd Multi-Agent-Custom-Automation-Engine-Solution-Accelerator
```

### 2. Instale Dependências

```bash
cd src/backend
pip install -r requirements.txt
```

### 3. Configure Variáveis de Ambiente

Crie um arquivo `.env` em `src/backend/`:

```env
# Azure Subscription
AZURE_AI_SUBSCRIPTION_ID=<your-subscription-id>

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=<your-app-insights-connection-string>

# Azure Credentials (opcional para desenvolvimento local)
AZURE_CLIENT_ID=<managed-identity-client-id>
AZURE_TENANT_ID=<your-tenant-id>
```

---

## Configuração

### Configuração de Thresholds

Os thresholds padrão podem ser configurados ao chamar a API:

| Métrica | Threshold Padrão | Descrição |
|---------|------------------|-----------|
| CPU | 80% | Instâncias com CPU > 80% são marcadas como degraded |
| Memória | 85% | Instâncias com memória > 85% são marcadas como degraded |

### Health Status

| Status | Descrição |
|--------|-----------|
| `healthy` | Todas as instâncias rodando normalmente, métricas dentro dos limites |
| `degraded` | Algumas instâncias com problemas ou métricas excedendo thresholds |
| `unhealthy` | Mais de 50% das instâncias com falha ou todos portais inacessíveis |
| `unknown` | Não foi possível determinar o status (ex: VMSS vazio) |

---

## Uso da API

### 1. Verificar Saúde do VMSS

**Endpoint**: `GET /api/monitoring/vmss/{resource_group}/{vmss_name}`

**Parâmetros de Query**:
- `portal_urls` (opcional): URLs separadas por vírgula para verificar
- `cpu_threshold` (opcional, padrão: 80.0): Threshold de CPU em %
- `memory_threshold` (opcional, padrão: 85.0): Threshold de memória em %

**Exemplo de Request**:

```bash
curl -X GET "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss?portal_urls=https://portal1.com,https://portal2.com&cpu_threshold=75&memory_threshold=80"
```

**Exemplo de Response**:

```json
{
  "vmss_name": "my-vmss",
  "resource_group": "my-rg",
  "subscription_id": "12345678-1234-1234-1234-123456789012",
  "timestamp": "2025-10-16T10:30:00.000Z",
  "overall_health": "healthy",
  "instance_count": 3,
  "healthy_instances": 3,
  "unhealthy_instances": 0,
  "capacity": {
    "min": 2,
    "current": 3,
    "max": 10
  },
  "avg_cpu_percent": 45.2,
  "avg_memory_percent": 62.5,
  "instances": [
    {
      "instance_id": "0",
      "instance_name": "my-vmss_0",
      "power_state": "running",
      "provisioning_state": "Succeeded",
      "health_status": "healthy",
      "cpu_percent": 42.5,
      "memory_percent": 60.0,
      "latest_model": true,
      "protection_policy": {
        "protect_from_scale_in": false,
        "protect_from_scale_set_actions": false
      }
    }
  ],
  "portal_checks": [
    {
      "url": "https://portal1.com",
      "is_available": true,
      "status_code": 200,
      "response_time_ms": 145.3,
      "error_message": null,
      "timestamp": "2025-10-16T10:30:00.000Z"
    }
  ]
}
```

### 2. Verificar Apenas Portais

**Endpoint**: `GET /api/monitoring/portals`

**Parâmetros de Query**:
- `urls` (obrigatório): URLs separadas por vírgula

**Exemplo de Request**:

```bash
curl -X GET "http://localhost:8000/api/monitoring/portals?urls=https://example.com,https://api.example.com"
```

**Exemplo de Response**:

```json
{
  "total_portals": 2,
  "available_portals": 2,
  "unavailable_portals": 0,
  "checks": [
    {
      "url": "https://example.com",
      "is_available": true,
      "status_code": 200,
      "response_time_ms": 123.4,
      "error_message": null,
      "timestamp": "2025-10-16T10:30:00.000Z"
    },
    {
      "url": "https://api.example.com",
      "is_available": true,
      "status_code": 200,
      "response_time_ms": 89.2,
      "error_message": null,
      "timestamp": "2025-10-16T10:30:00.000Z"
    }
  ]
}
```

---

## Deploy no Azure

### 1. Usando Azure Developer CLI (azd)

```bash
# Login no Azure
azd auth login

# Inicializar projeto
azd init

# Deploy da infraestrutura e aplicação
azd up
```

### 2. Deploy Manual com Bicep

#### Passo 1: Criar Resource Group

```bash
az group create --name rg-vmss-monitoring --location eastus
```

#### Passo 2: Deploy do VMSS

```bash
az deployment group create \
  --resource-group rg-vmss-monitoring \
  --template-file infra/modules/vmss-monitoring.bicep \
  --parameters \
    vmssName=my-vmss \
    adminUsername=azureuser \
    adminPassword='YourSecurePassword123!' \
    logAnalyticsWorkspaceId=/subscriptions/.../workspaces/... \
    subnetId=/subscriptions/.../subnets/default
```

#### Passo 3: Deploy do App Service

```bash
# Criar App Service Plan
az appservice plan create \
  --name plan-vmss-monitoring \
  --resource-group rg-vmss-monitoring \
  --is-linux \
  --sku P1v3

# Criar Web App
az webapp create \
  --name app-vmss-monitoring \
  --resource-group rg-vmss-monitoring \
  --plan plan-vmss-monitoring \
  --runtime "PYTHON:3.11"

# Deploy do código
cd src/backend
zip -r app.zip .
az webapp deployment source config-zip \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --src app.zip
```

#### Passo 4: Configurar Variáveis de Ambiente

```bash
az webapp config appsettings set \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --settings \
    AZURE_AI_SUBSCRIPTION_ID=<subscription-id> \
    APPLICATIONINSIGHTS_CONNECTION_STRING=<connection-string>
```

#### Passo 5: Habilitar Managed Identity

```bash
az webapp identity assign \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring

# Obter o ID da identidade
IDENTITY_ID=$(az webapp identity show \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --query principalId -o tsv)

# Atribuir permissões
az role assignment create \
  --assignee $IDENTITY_ID \
  --role "Reader" \
  --scope /subscriptions/<subscription-id>/resourceGroups/rg-vmss-monitoring
```

---

## Monitoramento e Alertas

### Métricas Disponíveis no Application Insights

1. **VMSSHealthCheckCompleted**
   - Propriedades: `vmss_name`, `resource_group`, `overall_health`, `instance_count`
   - Uso: Rastrear verificações de saúde bem-sucedidas

2. **VMSSHealthCheckError**
   - Propriedades: `vmss_name`, `resource_group`, `error`
   - Uso: Detectar falhas no monitoramento

3. **PortalHealthCheckCompleted**
   - Propriedades: `total_portals`, `available_portals`
   - Uso: Rastrear disponibilidade de portais

### Alertas Automáticos (via Bicep)

O módulo Bicep cria automaticamente:

1. **High CPU Alert**
   - Condição: CPU média > 80% por 5 minutos
   - Severidade: 2 (Warning)

2. **Low Memory Alert**
   - Condição: Memória disponível < 1GB por 5 minutos
   - Severidade: 2 (Warning)

### Criar Alertas Personalizados

```bash
az monitor metrics alert create \
  --name unhealthy-instances-alert \
  --resource-group rg-vmss-monitoring \
  --scopes /subscriptions/.../virtualMachineScaleSets/my-vmss \
  --condition "count HealthCheck where Status == 'Unhealthy' > 2" \
  --window-size 5m \
  --evaluation-frequency 1m
```

---

## Exemplos Práticos

### Exemplo 1: Script Python para Monitoramento Contínuo

```python
import asyncio
import aiohttp
from datetime import datetime

async def monitor_vmss_continuously(
    resource_group: str,
    vmss_name: str,
    interval_seconds: int = 60
):
    """Monitora VMSS continuamente"""

    api_url = f"http://localhost:8000/api/monitoring/vmss/{resource_group}/{vmss_name}"

    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(api_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        print(f"[{datetime.now()}] Health: {data['overall_health']}")
                        print(f"  Instances: {data['healthy_instances']}/{data['instance_count']}")
                        print(f"  Avg CPU: {data['avg_cpu_percent']}%")
                        print(f"  Avg Memory: {data['avg_memory_percent']}%")
                    else:
                        print(f"Error: {response.status}")

            except Exception as e:
                print(f"Exception: {e}")

            await asyncio.sleep(interval_seconds)

# Executar
asyncio.run(monitor_vmss_continuously("my-rg", "my-vmss"))
```

### Exemplo 2: Dashboard com Streamlit

```python
import streamlit as st
import requests
import pandas as pd

st.title("VMSS Health Dashboard")

resource_group = st.text_input("Resource Group", "my-rg")
vmss_name = st.text_input("VMSS Name", "my-vmss")

if st.button("Check Health"):
    url = f"http://localhost:8000/api/monitoring/vmss/{resource_group}/{vmss_name}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()

        # Métricas principais
        col1, col2, col3 = st.columns(3)
        col1.metric("Overall Health", data['overall_health'])
        col2.metric("Healthy Instances", f"{data['healthy_instances']}/{data['instance_count']}")
        col3.metric("Avg CPU", f"{data['avg_cpu_percent']:.1f}%")

        # Tabela de instâncias
        instances_df = pd.DataFrame(data['instances'])
        st.dataframe(instances_df)
```

### Exemplo 3: Integração com Azure Logic Apps

Crie um Logic App para executar verificações periódicas:

```json
{
  "definition": {
    "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
    "triggers": {
      "Recurrence": {
        "type": "Recurrence",
        "recurrence": {
          "frequency": "Minute",
          "interval": 5
        }
      }
    },
    "actions": {
      "HTTP_Get_VMSS_Health": {
        "type": "Http",
        "inputs": {
          "method": "GET",
          "uri": "https://your-app-service.azurewebsites.net/api/monitoring/vmss/my-rg/my-vmss"
        }
      },
      "Condition_Check_Health": {
        "type": "If",
        "expression": {
          "equals": [
            "@body('HTTP_Get_VMSS_Health')['overall_health']",
            "unhealthy"
          ]
        },
        "actions": {
          "Send_Email_Alert": {
            "type": "ApiConnection",
            "inputs": {
              "host": {
                "connection": {
                  "name": "@parameters('$connections')['office365']['connectionId']"
                }
              },
              "method": "post",
              "body": {
                "To": "admin@example.com",
                "Subject": "VMSS Unhealthy Alert",
                "Body": "VMSS @{body('HTTP_Get_VMSS_Health')['vmss_name']} is unhealthy!"
              },
              "path": "/v2/Mail"
            }
          }
        }
      }
    }
  }
}
```

---

## Troubleshooting

### Problema: "Azure subscription ID not configured"

**Solução**: Configure a variável de ambiente `AZURE_AI_SUBSCRIPTION_ID`

```bash
export AZURE_AI_SUBSCRIPTION_ID=<your-subscription-id>
```

### Problema: Métricas de CPU/Memória retornam `null`

**Causa**: Azure Monitor Agent pode não estar instalado ou configurado

**Solução**:
1. Verifique se o agente está instalado:
```bash
az vmss extension list --resource-group my-rg --vmss-name my-vmss
```

2. Instale o Azure Monitor Agent se necessário (já incluído no Bicep)

### Problema: Erro de autenticação

**Causa**: Managed Identity não tem permissões suficientes

**Solução**: Atribua as roles necessárias:

```bash
az role assignment create \
  --assignee <managed-identity-id> \
  --role "Monitoring Reader" \
  --scope /subscriptions/<subscription-id>
```

### Problema: Portal checks sempre retornam timeout

**Causa**: Timeout muito curto ou problemas de rede

**Solução**: Ajuste o timeout no código ([vmss_monitor.py](../src/backend/monitoring/vmss_monitor.py:452)):

```python
timeout = aiohttp.ClientTimeout(total=30)  # Aumentar para 30 segundos
```

### Problema: VMSS não encontrado

**Verificação**:

```bash
# Listar todos os VMSS na subscription
az vmss list --query "[].{Name:name, ResourceGroup:resourceGroup}" -o table

# Verificar VMSS específico
az vmss show --resource-group my-rg --name my-vmss
```

---

## Referências

- [Azure VMSS Documentation](https://docs.microsoft.com/azure/virtual-machine-scale-sets/)
- [Azure Monitor Metrics](https://docs.microsoft.com/azure/azure-monitor/essentials/metrics-supported)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Application Insights SDK](https://docs.microsoft.com/azure/azure-monitor/app/app-insights-overview)

---

## Suporte

Para problemas ou dúvidas:
1. Verifique os logs do Application Insights
2. Consulte a seção de Troubleshooting acima
3. Abra uma issue no repositório do projeto

---

**Desenvolvido para Multi-Agent Custom Automation Engine Solution Accelerator**
