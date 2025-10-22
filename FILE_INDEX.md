# Índice de Arquivos - VMSS Monitoring Solution

Índice completo de todos os arquivos da solução com descrições.

---

## 📁 Estrutura Completa

```
VMSS-Monitoring-Solution/
├── backend/                          # Backend Python
│   ├── monitoring/                   # Módulo de monitoramento
│   │   ├── __init__.py              # Exports do módulo
│   │   └── vmss_monitor.py          # ⭐ Classe principal VMSSMonitor
│   ├── tests/                       # Testes unitários
│   │   └── test_vmss_monitor.py     # ⭐ Testes do VMSSMonitor
│   ├── app.py                       # ⭐ FastAPI application
│   ├── requirements.txt             # ⭐ Dependências Python
│   └── .env.example                 # ⭐ Template de variáveis
│
├── infrastructure/                   # Infraestrutura como código
│   └── vmss-monitoring.bicep        # ⭐ Template Bicep VMSS
│
├── scripts/                         # Scripts utilitários
│   ├── deploy-vmss.sh              # ⭐ Deploy infraestrutura
│   ├── deploy-app-service.sh       # ⭐ Deploy App Service
│   ├── run-local.sh                # Executar localmente
│   └── run-tests.sh                # Executar testes
│
├── examples/                        # Exemplos de uso
│   ├── check_health.py             # Verificação simples
│   └── monitor_continuous.py       # Monitoramento contínuo
│
├── docs/                            # Documentação
│   └── VMSS_MONITORING_GUIDE.md    # ⭐ Guia completo
│
├── README.md                        # ⭐ Documentação principal
├── QUICKSTART.md                    # Guia rápido
├── DEPLOYMENT_CHECKLIST.md          # Checklist de deploy
└── FILE_INDEX.md                    # Este arquivo
```

⭐ = Arquivo essencial

---

## 📄 Descrição dos Arquivos

### Backend - Código Principal

#### `backend/monitoring/vmss_monitor.py`
**Propósito**: Módulo principal de monitoramento VMSS
**Funções**:
- Classe `VMSSMonitor` para interação com Azure
- Coleta de métricas via Azure Monitor
- Verificação de saúde de instâncias
- Validação de portais HTTP/HTTPS
- Cálculo de health status

**Classes principais**:
- `HealthStatus`: Enum de status (healthy, degraded, unhealthy, unknown)
- `VMInstanceHealth`: Informações de saúde de uma instância
- `PortalHealthCheck`: Resultado de verificação de portal
- `VMSSHealthReport`: Relatório completo de saúde
- `VMSSMonitor`: Classe principal de monitoramento

**Dependências**:
- `azure-mgmt-compute`: Gerenciamento de VMSS
- `azure-mgmt-monitor`: Coleta de métricas
- `aiohttp`: Verificação de portais

---

#### `backend/app.py`
**Propósito**: API REST FastAPI
**Endpoints**:
- `GET /`: Informações da API
- `GET /healthz`: Health check
- `GET /api/monitoring/vmss/{rg}/{vmss}`: Monitorar VMSS
- `GET /api/monitoring/portals`: Verificar portais

**Configuração**:
- CORS configurável via env vars
- Integração com Application Insights
- Logs estruturados
- Tratamento de erros

---

#### `backend/requirements.txt`
**Propósito**: Dependências Python
**Principais pacotes**:
- `fastapi==0.109.0`: Framework web
- `azure-mgmt-compute==30.5.0`: SDK VMSS
- `azure-mgmt-monitor==6.0.2`: SDK Monitor
- `aiohttp==3.9.3`: Cliente HTTP assíncrono
- `pytest==8.0.0`: Framework de testes

---

#### `backend/.env.example`
**Propósito**: Template de variáveis de ambiente
**Variáveis principais**:
- `AZURE_SUBSCRIPTION_ID`: Subscription Azure (obrigatório)
- `APPLICATIONINSIGHTS_CONNECTION_STRING`: App Insights
- `DEFAULT_CPU_THRESHOLD`: Threshold CPU (padrão: 80%)
- `DEFAULT_MEMORY_THRESHOLD`: Threshold memória (padrão: 85%)
- `LOG_LEVEL`: Nível de log (INFO, DEBUG, etc.)

---

### Backend - Testes

#### `backend/tests/test_vmss_monitor.py`
**Propósito**: Testes unitários do VMSSMonitor
**Cobertura**:
- Criação de objetos de dados
- Determinação de health status
- Verificação de portais
- Coleta de métricas (mocked)
- Context manager assíncrono
- Tratamento de erros

**Fixtures**:
- `mock_subscription_id`
- `mock_credential`
- `vmss_monitor`

**15+ testes** cobrindo todos os cenários

---

### Infraestrutura

#### `infrastructure/vmss-monitoring.bicep`
**Propósito**: Template para criar VMSS no Azure
**Recursos criados**:
- Virtual Machine Scale Set (2-10 instâncias)
- Load Balancer com health probes
- Public IP
- Auto-scaling rules (CPU e memória)
- Azure Monitor Agent extension
- Diagnostic Settings
- Metric Alerts (CPU e memória)
- Action Groups

**Parâmetros**:
- `vmssName`: Nome do VMSS
- `adminUsername/Password`: Credenciais admin
- `vmSize`: Tamanho da VM (padrão: Standard_D2s_v3)
- `instanceCountMin/Max/Default`: Configuração de scale
- `logAnalyticsWorkspaceId`: Workspace para logs
- `subnetId`: Subnet para instâncias
- `enableZoneRedundancy`: Habilitar zonas

---

### Scripts

#### `scripts/deploy-vmss.sh`
**Propósito**: Deploy automatizado da infraestrutura VMSS
**Ações**:
1. Verifica Azure CLI
2. Realiza login (se necessário)
3. Cria Resource Group
4. Cria Log Analytics Workspace
5. Cria Virtual Network
6. Deploy Bicep template
7. Exibe informações de deployment

**Variáveis de ambiente**:
- `RESOURCE_GROUP`: Nome do RG (padrão: rg-vmss-monitoring)
- `LOCATION`: Região Azure (padrão: eastus)
- `VMSS_NAME`: Nome do VMSS (padrão: vmss-monitoring)

---

#### `scripts/deploy-app-service.sh`
**Propósito**: Deploy do App Service com a API
**Ações**:
1. Cria App Service Plan (P1v3)
2. Cria Web App com Python 3.11
3. Habilita Managed Identity
4. Atribui roles (Reader, Monitoring Reader)
5. Configura variáveis de ambiente
6. Faz deploy do código (zip)
7. Exibe URL da aplicação

**Saída**:
- URL do app: `https://app-name.azurewebsites.net`
- Link para docs: `/docs`

---

#### `scripts/run-local.sh`
**Propósito**: Executar API localmente para desenvolvimento
**Ações**:
1. Cria `.env` se não existir
2. Cria virtualenv se não existir
3. Instala dependências
4. Executa `python app.py`

**Plataforma**: Linux/Mac (use Git Bash no Windows)

---

#### `scripts/run-tests.sh`
**Propósito**: Executar suite de testes
**Ações**:
1. Ativa virtualenv
2. Instala pytest e plugins
3. Executa testes com coverage
4. Gera relatório HTML

**Saída**: `backend/htmlcov/index.html`

---

### Exemplos

#### `examples/check_health.py`
**Propósito**: Script para verificação única de saúde
**Uso**:
```bash
python check_health.py \
  --resource-group my-rg \
  --vmss-name my-vmss \
  --portals "https://portal.com"
```

**Funcionalidades**:
- Verifica saúde do VMSS
- Exibe status formatado com emojis
- Mostra detalhes de cada instância
- Valida portais
- Suporte para output JSON

---

#### `examples/monitor_continuous.py`
**Propósito**: Monitoramento contínuo em loop
**Uso**:
```bash
python monitor_continuous.py \
  --resource-group my-rg \
  --vmss-name my-vmss \
  --interval 60
```

**Funcionalidades**:
- Loop de verificação periódica
- Output formatado em tempo real
- Alertas visuais para problemas
- Ctrl+C para parar

---

### Documentação

#### `docs/VMSS_MONITORING_GUIDE.md`
**Propósito**: Documentação completa da solução
**Conteúdo**:
- Visão geral e arquitetura
- Guia de instalação detalhado
- Configuração de Azure
- Uso da API com exemplos
- Deploy passo a passo
- Integração com Azure Monitor
- Troubleshooting
- Referências

**Tamanho**: ~400 linhas
**Seções**: 10+

---

#### `README.md`
**Propósito**: Documentação principal do projeto
**Conteúdo**:
- Visão geral da solução
- Início rápido
- Estrutura do projeto
- Guias de deployment
- Exemplos de uso
- Troubleshooting

**Público**: Desenvolvedores e DevOps

---

#### `QUICKSTART.md`
**Propósito**: Guia ultra-rápido
**Conteúdo**:
- Setup em 5 minutos
- Comandos essenciais
- Troubleshooting básico

**Público**: Usuários que querem testar rapidamente

---

#### `DEPLOYMENT_CHECKLIST.md`
**Propósito**: Checklist para deployment em produção
**Conteúdo**:
- Pré-requisitos
- Checklist de infraestrutura
- Checklist de aplicação
- Validações pós-deploy
- Troubleshooting

**Público**: DevOps e SRE

---

#### `FILE_INDEX.md`
**Propósito**: Este arquivo - índice de todos os arquivos
**Conteúdo**:
- Estrutura completa
- Descrição de cada arquivo
- Propósito e funcionalidades

---

## 🎯 Arquivos Essenciais por Caso de Uso

### Para Desenvolvedores
1. `backend/monitoring/vmss_monitor.py` - Código principal
2. `backend/app.py` - API REST
3. `backend/tests/test_vmss_monitor.py` - Testes
4. `scripts/run-local.sh` - Executar local
5. `README.md` - Documentação

### Para DevOps
1. `infrastructure/vmss-monitoring.bicep` - Infraestrutura
2. `scripts/deploy-vmss.sh` - Deploy VMSS
3. `scripts/deploy-app-service.sh` - Deploy App
4. `DEPLOYMENT_CHECKLIST.md` - Checklist
5. `docs/VMSS_MONITORING_GUIDE.md` - Guia completo

### Para Usuários Finais
1. `README.md` - Overview
2. `QUICKSTART.md` - Início rápido
3. `examples/check_health.py` - Exemplo simples
4. `examples/monitor_continuous.py` - Monitoramento
5. API Docs: `/docs` endpoint

---

## 📊 Estatísticas

- **Total de arquivos**: 19
- **Código Python**: ~2000 linhas
- **Testes**: ~500 linhas
- **Bicep**: ~450 linhas
- **Documentação**: ~1500 linhas
- **Scripts**: ~300 linhas

---

## 🔄 Fluxo de Arquivos

### Desenvolvimento Local
```
.env.example → .env → app.py → vmss_monitor.py → Azure APIs
```

### Deployment
```
deploy-vmss.sh → vmss-monitoring.bicep → Azure VMSS
deploy-app-service.sh → app.py + vmss_monitor.py → App Service
```

### Monitoramento
```
Azure VMSS → vmss_monitor.py → app.py → API Response → examples/
```

---

**Última atualização**: 2025-10-16
**Versão**: 1.0.0
