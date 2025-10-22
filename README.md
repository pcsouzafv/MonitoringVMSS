# Azure VMSS Monitoring Solution

Solução completa para monitoramento de **Virtual Machine Scale Sets (VMSS)** no Azure, incluindo verificação de saúde, métricas de CPU/memória e validação de portais.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Início Rápido](#início-rápido)
- [Deployment](#deployment)
- [Uso](#uso)
- [Exemplos](#exemplos)
- [Documentação](#documentação)

---

## 🎯 Visão Geral

Esta solução fornece uma API REST completa para monitorar VMSS no Azure, permitindo:

- ✅ Verificação de saúde de todas as instâncias do VMSS
- 📊 Coleta de métricas de CPU e memória em tempo real
- 🌐 Validação de disponibilidade de portais/endpoints
- ⚡ Auto-scaling baseado em métricas
- 🔔 Alertas automáticos via Azure Monitor
- 📈 Integração com Application Insights

## 🚀 Funcionalidades

### Monitoramento de Instâncias
- Estado de energia (power state) de cada VM
- Estado de provisionamento
- Modelo aplicado (latest model)
- Políticas de proteção

### Métricas em Tempo Real
- **CPU**: Percentual de uso (últimos 5 minutos)
- **Memória**: Bytes disponíveis
- Thresholds configuráveis
- Agregação automática

### Validação de Portais
- Verificação HTTP/HTTPS
- Tempo de resposta
- Status codes
- Detecção de erros

### Health Status
- `healthy`: Todas instâncias OK, métricas normais
- `degraded`: Algumas instâncias com problemas ou métricas elevadas
- `unhealthy`: Maioria das instâncias com falha
- `unknown`: Não foi possível determinar

---

## 📁 Estrutura do Projeto

```
VMSS-Monitoring-Solution/
├── backend/                    # Código Python da API
│   ├── monitoring/            # Módulo de monitoramento VMSS
│   │   ├── vmss_monitor.py   # Classe principal VMSSMonitor
│   │   └── __init__.py
│   ├── tests/                 # Testes unitários
│   │   └── test_vmss_monitor.py
│   ├── app.py                 # FastAPI application
│   ├── requirements.txt       # Dependências Python
│   └── .env.example          # Template de variáveis de ambiente
│
├── infrastructure/            # Infraestrutura como código
│   └── vmss-monitoring.bicep # Template Bicep para VMSS
│
├── scripts/                   # Scripts de deployment e utilitários
│   ├── deploy-vmss.sh        # Deploy da infraestrutura VMSS
│   ├── deploy-app-service.sh # Deploy do App Service
│   ├── run-local.sh          # Executar localmente
│   └── run-tests.sh          # Executar testes
│
├── examples/                  # Exemplos de uso
│   ├── check_health.py       # Verificação simples de saúde
│   └── monitor_continuous.py # Monitoramento contínuo
│
├── docs/                      # Documentação completa
│   └── VMSS_MONITORING_GUIDE.md
│
└── README.md                  # Este arquivo
```

---

## ⚡ Início Rápido

### Pré-requisitos

- Python 3.11+
- Azure CLI instalado e configurado
- Subscription Azure ativa
- Permissões: `Reader` e `Monitoring Reader`

### 1. Configuração Local

```bash
# Clone ou navegue até a pasta
cd VMSS-Monitoring-Solution/backend

# Copie o arquivo de ambiente
cp .env.example .env

# Edite .env e adicione:
# AZURE_SUBSCRIPTION_ID=your-subscription-id
nano .env

# Crie ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instale dependências
pip install -r requirements.txt
```

### 2. Executar Localmente

**Opção A: Script automatizado (Linux/Mac)**
```bash
cd ../scripts
chmod +x run-local.sh
./run-local.sh
```

**Opção B: Manualmente**
```bash
cd backend
python app.py
```

A API estará disponível em:
- **API**: http://localhost:8000
- **Documentação**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/healthz

### 3. Testar a API

```bash
# Verificar saúde do VMSS
curl "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss"

# Com portais e thresholds customizados
curl "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss?portal_urls=https://portal1.com,https://portal2.com&cpu_threshold=75"

# Verificar apenas portais
curl "http://localhost:8000/api/monitoring/portals?urls=https://example.com"
```

---

## 🌐 Deployment

### Deploy no Azure

#### Passo 1: Deploy da Infraestrutura VMSS

```bash
cd scripts
chmod +x deploy-vmss.sh

# Configure as variáveis (opcional)
export RESOURCE_GROUP="rg-vmss-monitoring"
export LOCATION="eastus"
export VMSS_NAME="vmss-prod"

# Execute o deploy
./deploy-vmss.sh
```

Isso irá criar:
- Resource Group
- Virtual Network e Subnet
- Log Analytics Workspace
- VMSS com 2-10 instâncias
- Load Balancer com health probes
- Auto-scaling configurado
- Alertas automáticos

#### Passo 2: Deploy do App Service

```bash
chmod +x deploy-app-service.sh

# Configure (opcional)
export APP_NAME="app-vmss-monitor-prod"
export APP_PLAN="plan-premium"

# Execute o deploy
./deploy-app-service.sh
```

Isso irá criar:
- App Service Plan (P1v3)
- Web App com Python 3.11
- Managed Identity configurada
- Permissões atribuídas
- Deploy do código

#### Passo 3: Verificar o Deploy

```bash
# A URL será exibida no final do script
curl https://your-app-name.azurewebsites.net/healthz

# Testar endpoint de monitoramento
curl "https://your-app-name.azurewebsites.net/api/monitoring/vmss/rg-vmss-monitoring/vmss-prod"
```

---

## 💻 Uso

### API Endpoints

#### 1. Monitorar VMSS

```
GET /api/monitoring/vmss/{resource_group}/{vmss_name}
```

**Query Parameters:**
- `portal_urls` (opcional): URLs separadas por vírgula
- `cpu_threshold` (opcional, padrão: 80.0): Threshold de CPU
- `memory_threshold` (opcional, padrão: 85.0): Threshold de memória

**Exemplo de Response:**
```json
{
  "vmss_name": "vmss-prod",
  "overall_health": "healthy",
  "instance_count": 3,
  "healthy_instances": 3,
  "avg_cpu_percent": 45.2,
  "avg_memory_percent": 62.5,
  "instances": [...],
  "portal_checks": [...]
}
```

#### 2. Verificar Portais

```
GET /api/monitoring/portals?urls=https://portal1.com,https://portal2.com
```

**Response:**
```json
{
  "total_portals": 2,
  "available_portals": 2,
  "checks": [...]
}
```

### Usando Python SDK

```python
from monitoring.vmss_monitor import VMSSMonitor

async with VMSSMonitor(subscription_id="your-sub-id") as monitor:
    report = await monitor.get_vmss_health(
        resource_group="my-rg",
        vmss_name="my-vmss",
        portal_urls=["https://portal.com"],
        cpu_threshold=75.0,
        memory_threshold=80.0
    )

    print(f"Health: {report.overall_health}")
    print(f"Instances: {report.instance_count}")
```

---

## 📚 Exemplos

### Exemplo 1: Verificação Simples

```bash
cd examples

python check_health.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-prod \
  --portals "https://portal1.com,https://portal2.com"
```

### Exemplo 2: Monitoramento Contínuo

```bash
python monitor_continuous.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-prod \
  --interval 60 \
  --portals "https://portal1.com"
```

Output:
```
[2025-10-16 10:30:00] Check #1
  Overall Health: ✅ HEALTHY
  Instances: 3/3 healthy
  Avg CPU: 🟢 45.2%
  Avg Memory: 🟢 62.5%
  Portals: ✅ All available
```

### Exemplo 3: Integração com Scripts

```bash
# Bash script para alertar se unhealthy
#!/bin/bash
HEALTH=$(curl -s "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss" | jq -r '.overall_health')

if [ "$HEALTH" == "unhealthy" ]; then
    echo "ALERT: VMSS is unhealthy!"
    # Enviar email, Slack, etc.
fi
```

### Exemplo 4: PowerShell

```powershell
# Verificar saúde e exportar para CSV
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss"

$response.instances | Export-Csv -Path "vmss-health.csv" -NoTypeInformation

Write-Host "Overall Health: $($response.overall_health)"
```

---

## 📖 Documentação

### Documentação Completa
Consulte [VMSS_MONITORING_GUIDE.md](docs/VMSS_MONITORING_GUIDE.md) para:
- Guia detalhado de instalação
- Configuração avançada
- Exemplos de integração
- Troubleshooting
- Referências de API

### Swagger/OpenAPI
Acesse a documentação interativa da API:
- Local: http://localhost:8000/docs
- Produção: https://your-app.azurewebsites.net/docs

### Testes

```bash
# Executar todos os testes
cd scripts
./run-tests.sh

# Ou manualmente
cd backend
pytest tests/ -v --cov=monitoring
```

---

## 🔧 Configuração Avançada

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `AZURE_SUBSCRIPTION_ID` | ID da subscription Azure | Obrigatório |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Application Insights | Opcional |
| `DEFAULT_CPU_THRESHOLD` | Threshold padrão de CPU | 80.0 |
| `DEFAULT_MEMORY_THRESHOLD` | Threshold padrão de memória | 85.0 |
| `PORTAL_CHECK_TIMEOUT` | Timeout para portais (s) | 10 |
| `LOG_LEVEL` | Nível de log | INFO |

### Autenticação

A solução usa **Azure Managed Identity** em produção e `DefaultAzureCredential` para desenvolvimento local.

Para desenvolvimento local, configure:
```bash
az login
```

### Permissões Necessárias

A Managed Identity ou usuário precisa de:
- `Reader` no Resource Group ou Subscription
- `Monitoring Reader` para acessar métricas

---

## 🤝 Contribuindo

Sugestões e melhorias são bem-vindas!

---

## 📄 Licença

Este projeto é parte do Multi-Agent Custom Automation Engine Solution Accelerator.

---

## 🆘 Suporte

### Troubleshooting Comum

**Erro: "Azure subscription ID not configured"**
- Configure `AZURE_SUBSCRIPTION_ID` no `.env`

**Métricas retornam `null`**
- Instale o Azure Monitor Agent no VMSS
- Aguarde alguns minutos após deploy

**Erro de autenticação**
- Execute `az login` localmente
- Verifique permissões da Managed Identity

### Logs

```bash
# Ver logs do App Service
az webapp log tail --name your-app-name --resource-group rg-vmss-monitoring

# Ver logs locais
tail -f backend/app.log
```

---

**Desenvolvido para Azure VMSS Monitoring** 🚀
