# Comandos Úteis - VMSS Monitoring

Referência rápida de comandos para trabalhar com a solução.

---

## 🚀 Desenvolvimento Local

### Setup Inicial
```bash
# Navegar para a pasta
cd VMSS-Monitoring-Solution/backend

# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente (Linux/Mac)
source venv/bin/activate

# Ativar ambiente (Windows)
venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt

# Copiar arquivo de ambiente
cp .env.example .env

# Editar .env
nano .env  # ou code .env
```

### Executar API
```bash
# Método 1: Diretamente
cd backend
python app.py

# Método 2: Com uvicorn
uvicorn app:app --reload --port 8000

# Método 3: Script automatizado (Linux/Mac)
cd scripts
./run-local.sh
```

### Testar API Local
```bash
# Health check
curl http://localhost:8000/healthz

# Listar endpoints
curl http://localhost:8000/

# Monitorar VMSS
curl "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss"

# Com portais
curl "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss?portal_urls=https://portal1.com,https://portal2.com"

# Verificar apenas portais
curl "http://localhost:8000/api/monitoring/portals?urls=https://example.com,https://api.example.com"
```

### Executar Testes
```bash
# Método 1: Script automatizado
cd scripts
./run-tests.sh

# Método 2: Pytest direto
cd backend
pytest tests/ -v

# Com coverage
pytest tests/ -v --cov=monitoring --cov-report=html

# Teste específico
pytest tests/test_vmss_monitor.py::TestVMSSMonitor::test_vmss_monitor_initialization -v

# Ver coverage HTML
open htmlcov/index.html  # Mac
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

---

## ☁️ Azure CLI - VMSS

### Listar VMSS
```bash
# Listar todos os VMSS na subscription
az vmss list --output table

# Listar em um resource group específico
az vmss list --resource-group rg-vmss-monitoring --output table

# Ver detalhes de um VMSS
az vmss show --resource-group rg-vmss-monitoring --name vmss-monitoring

# Ver detalhes formatado
az vmss show --resource-group rg-vmss-monitoring --name vmss-monitoring --query "{Name:name, Location:location, SKU:sku, Capacity:sku.capacity}" -o table
```

### Gerenciar Instâncias
```bash
# Listar instâncias
az vmss list-instances --resource-group rg-vmss-monitoring --name vmss-monitoring --output table

# Ver detalhes de uma instância
az vmss get-instance-view --resource-group rg-vmss-monitoring --name vmss-monitoring --instance-id 0

# Verificar power state
az vmss get-instance-view --resource-group rg-vmss-monitoring --name vmss-monitoring --instance-id 0 --query "statuses[?starts_with(code, 'PowerState/')].code" -o tsv

# Restart de instância
az vmss restart --resource-group rg-vmss-monitoring --name vmss-monitoring --instance-ids 0

# Deletar instância
az vmss delete-instances --resource-group rg-vmss-monitoring --name vmss-monitoring --instance-ids 0
```

### Scale Manual
```bash
# Ver capacidade atual
az vmss show --resource-group rg-vmss-monitoring --name vmss-monitoring --query "sku.capacity"

# Escalar para N instâncias
az vmss scale --resource-group rg-vmss-monitoring --name vmss-monitoring --new-capacity 5

# Ver status do scaling
az vmss list-instances --resource-group rg-vmss-monitoring --name vmss-monitoring --query "[].{Name:name, Status:provisioningState}" -o table
```

### Auto-scaling
```bash
# Listar regras de auto-scale
az monitor autoscale list --resource-group rg-vmss-monitoring --output table

# Ver detalhes de auto-scale
az monitor autoscale show --resource-group rg-vmss-monitoring --name vmss-monitoring-autoscale

# Habilitar auto-scaling
az monitor autoscale update --resource-group rg-vmss-monitoring --name vmss-monitoring-autoscale --enabled true

# Desabilitar auto-scaling
az monitor autoscale update --resource-group rg-vmss-monitoring --name vmss-monitoring-autoscale --enabled false
```

### Métricas
```bash
# Listar métricas disponíveis
az monitor metrics list-definitions --resource /subscriptions/{sub-id}/resourceGroups/rg-vmss-monitoring/providers/Microsoft.Compute/virtualMachineScaleSets/vmss-monitoring

# Ver CPU dos últimos 5 minutos
az monitor metrics list \
  --resource /subscriptions/{sub-id}/resourceGroups/rg-vmss-monitoring/providers/Microsoft.Compute/virtualMachineScaleSets/vmss-monitoring \
  --metric "Percentage CPU" \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-01T01:00:00Z \
  --interval PT1M

# Ver memória disponível
az monitor metrics list \
  --resource /subscriptions/{sub-id}/resourceGroups/rg-vmss-monitoring/providers/Microsoft.Compute/virtualMachineScaleSets/vmss-monitoring \
  --metric "Available Memory Bytes" \
  --aggregation Average
```

---

## ☁️ Azure CLI - App Service

### Gerenciar App Service
```bash
# Listar Web Apps
az webapp list --resource-group rg-vmss-monitoring --output table

# Ver detalhes do app
az webapp show --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Ver URL do app
az webapp show --resource-group rg-vmss-monitoring --name app-vmss-monitoring --query "defaultHostName" -o tsv

# Restart do app
az webapp restart --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Stop do app
az webapp stop --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Start do app
az webapp start --resource-group rg-vmss-monitoring --name app-vmss-monitoring
```

### Logs
```bash
# Tail de logs em tempo real
az webapp log tail --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Download de logs
az webapp log download --resource-group rg-vmss-monitoring --name app-vmss-monitoring --log-file logs.zip

# Habilitar logs
az webapp log config --resource-group rg-vmss-monitoring --name app-vmss-monitoring --application-logging filesystem --level information
```

### Configuração
```bash
# Listar app settings
az webapp config appsettings list --resource-group rg-vmss-monitoring --name app-vmss-monitoring --output table

# Adicionar/atualizar setting
az webapp config appsettings set \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --settings AZURE_SUBSCRIPTION_ID=your-id

# Deletar setting
az webapp config appsettings delete \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --setting-names AZURE_SUBSCRIPTION_ID
```

### Managed Identity
```bash
# Ver identity
az webapp identity show --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Habilitar identity
az webapp identity assign --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Ver roles da identity
IDENTITY_ID=$(az webapp identity show --resource-group rg-vmss-monitoring --name app-vmss-monitoring --query principalId -o tsv)
az role assignment list --assignee $IDENTITY_ID --output table

# Adicionar role
az role assignment create --assignee $IDENTITY_ID --role "Reader" --scope /subscriptions/{sub-id}
```

### Deployment
```bash
# Deploy via zip
cd backend
zip -r ../app.zip .
az webapp deployment source config-zip \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --src ../app.zip

# Ver deployment history
az webapp deployment list --resource-group rg-vmss-monitoring --name app-vmss-monitoring --output table

# Deploy via GitHub
az webapp deployment source config \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --repo-url https://github.com/user/repo \
  --branch main \
  --manual-integration
```

---

## ☁️ Azure CLI - Monitoring

### Alertas
```bash
# Listar alertas
az monitor metrics alert list --resource-group rg-vmss-monitoring --output table

# Ver detalhes de um alerta
az monitor metrics alert show --resource-group rg-vmss-monitoring --name vmss-monitoring-high-cpu-alert

# Criar alerta de CPU
az monitor metrics alert create \
  --name high-cpu-alert \
  --resource-group rg-vmss-monitoring \
  --scopes /subscriptions/{sub-id}/resourceGroups/rg-vmss-monitoring/providers/Microsoft.Compute/virtualMachineScaleSets/vmss-monitoring \
  --condition "avg Percentage CPU > 80" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --severity 2

# Deletar alerta
az monitor metrics alert delete --resource-group rg-vmss-monitoring --name high-cpu-alert
```

### Action Groups
```bash
# Listar action groups
az monitor action-group list --resource-group rg-vmss-monitoring --output table

# Criar action group com email
az monitor action-group create \
  --name critical-alerts \
  --resource-group rg-vmss-monitoring \
  --short-name "critical" \
  --email-receiver name=admin email=admin@example.com
```

### Log Analytics
```bash
# Listar workspaces
az monitor log-analytics workspace list --resource-group rg-vmss-monitoring --output table

# Query de logs
az monitor log-analytics query \
  --workspace {workspace-id} \
  --analytics-query "AppTraces | where TimeGenerated > ago(1h) | limit 10"
```

---

## 🐍 Python - Uso Direto

### Importar e Usar o Módulo
```python
import asyncio
from monitoring.vmss_monitor import VMSSMonitor

async def check_health():
    subscription_id = "your-subscription-id"

    async with VMSSMonitor(subscription_id=subscription_id) as monitor:
        report = await monitor.get_vmss_health(
            resource_group="rg-vmss-monitoring",
            vmss_name="vmss-monitoring",
            portal_urls=["https://portal.com"],
            cpu_threshold=75.0,
            memory_threshold=80.0
        )

        print(f"Health: {report.overall_health}")
        print(f"Instances: {report.instance_count}")
        print(f"Healthy: {report.healthy_instances}")
        print(f"CPU Avg: {report.avg_cpu_percent}%")

# Executar
asyncio.run(check_health())
```

### Verificar Apenas Portais
```python
import asyncio
from monitoring.vmss_monitor import VMSSMonitor

async def check_portals():
    async with VMSSMonitor(subscription_id="your-id") as monitor:
        results = await monitor._check_portals([
            "https://portal1.com",
            "https://portal2.com"
        ])

        for portal in results:
            status = "UP" if portal.is_available else "DOWN"
            print(f"{portal.url}: {status}")

asyncio.run(check_portals())
```

---

## 🔧 Git

### Clone e Setup
```bash
# Clone (se usar Git)
git clone <repo-url>
cd VMSS-Monitoring-Solution

# Ignorar .env
echo ".env" >> .gitignore
echo "venv/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Commit
git add .
git commit -m "Add VMSS monitoring solution"
git push
```

---

## 📊 Exemplos de Uso dos Scripts

### Script de Health Check
```bash
cd examples

# Básico
python check_health.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring

# Com portais
python check_health.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring \
  --portals "https://portal1.com,https://portal2.com"

# Com thresholds customizados
python check_health.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring \
  --cpu-threshold 70 \
  --memory-threshold 75

# Output JSON
python check_health.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring \
  --json > report.json
```

### Script de Monitoramento Contínuo
```bash
# Monitorar a cada 60 segundos
python monitor_continuous.py \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring \
  --interval 60

# Produção com portais
python monitor_continuous.py \
  --api-url https://app-vmss-monitoring.azurewebsites.net \
  --resource-group rg-vmss-monitoring \
  --vmss-name vmss-monitoring \
  --interval 30 \
  --portals "https://portal1.com,https://portal2.com"
```

---

## 🧪 Testes Rápidos

### Teste de Conexão Azure
```bash
# Login
az login

# Ver subscription
az account show

# Testar acesso ao VMSS
az vmss list --query "[].{Name:name, RG:resourceGroup}" -o table
```

### Teste da API
```bash
# Local
curl http://localhost:8000/healthz

# Produção
curl https://app-vmss-monitoring.azurewebsites.net/healthz

# Com formato
curl -s http://localhost:8000/healthz | python -m json.tool
```

### Teste de Permissões
```bash
# Ver identity
az webapp identity show \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --query principalId -o tsv

# Ver roles
IDENTITY_ID=$(az webapp identity show --resource-group rg-vmss-monitoring --name app-vmss-monitoring --query principalId -o tsv)
az role assignment list --assignee $IDENTITY_ID --all -o table
```

---

## 🗑️ Limpeza

### Deletar Recursos
```bash
# Deletar resource group completo (CUIDADO!)
az group delete --name rg-vmss-monitoring --yes --no-wait

# Deletar apenas o app
az webapp delete --resource-group rg-vmss-monitoring --name app-vmss-monitoring

# Deletar apenas o VMSS
az vmss delete --resource-group rg-vmss-monitoring --name vmss-monitoring

# Listar o que será deletado
az resource list --resource-group rg-vmss-monitoring --output table
```

---

## 💡 Dicas

### Performance
```bash
# Ver uso de recursos do app
az webapp show --resource-group rg-vmss-monitoring --name app-vmss-monitoring --query "{CPU:availabilityState, SKU:appServicePlanId}"

# Escalar App Service Plan
az appservice plan update \
  --resource-group rg-vmss-monitoring \
  --name plan-vmss-monitoring \
  --sku P2v3
```

### Debugging
```bash
# SSH no App Service (Windows)
az webapp create-remote-connection \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring

# Ver variáveis de ambiente
az webapp config appsettings list \
  --resource-group rg-vmss-monitoring \
  --name app-vmss-monitoring \
  --query "[].{Name:name, Value:value}" -o table
```

---

**Última atualização**: 2025-10-16
