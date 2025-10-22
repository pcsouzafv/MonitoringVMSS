# 💰 Estimativa de Custos - VMSS Monitoring Solution

## 📊 Resumo Executivo

### Custo Mensal Estimado (USD)

| Cenário | Custo Mínimo | Custo Típico | Custo Máximo |
|---------|--------------|--------------|--------------|
| **Desenvolvimento/Teste** | $50-80/mês | $100-150/mês | $200/mês |
| **Produção Pequena** | $150-200/mês | $250-350/mês | $500/mês |
| **Produção Média** | $300-400/mês | $500-700/mês | $1.000/mês |
| **Produção Grande** | $800-1.000/mês | $1.500-2.000/mês | $3.000+/mês |

---

## 🔍 Detalhamento de Custos por Recurso

### 1. 🖥️ Virtual Machine Scale Set (VMSS)

#### Custos de Compute (VMs)

**VM Size: Standard_D2s_v3** (padrão na solução)
- **Especificações**: 2 vCPUs, 8 GB RAM, 16 GB SSD
- **Preço por VM**: ~$70/mês (pay-as-you-go)
- **Preço com Reserved Instance (1 ano)**: ~$45/mês (-36%)
- **Preço com Reserved Instance (3 anos)**: ~$31/mês (-56%)

#### Cenários de Uso

**Desenvolvimento (2 VMs sempre ligadas)**
```
2 VMs × $70/mês = $140/mês
Com RI 1 ano: 2 × $45 = $90/mês ✅ ECONOMIA: $50/mês
```

**Produção Típica (3-5 VMs com auto-scale)**
```
Média de 4 VMs × $70/mês = $280/mês
Com RI 1 ano: 4 × $45 = $180/mês ✅ ECONOMIA: $100/mês
```

**Produção com Picos (2-10 VMs)**
```
Base: 2 VMs constantes = $140/mês (ou $90 com RI)
Picos: 4 VMs adicionais × 8h/dia × 22 dias = ~$93/mês
TOTAL: ~$233/mês (ou $183 com RI)
```

#### Discos Managed (Premium SSD)

**Por VM**:
- OS Disk (128 GB Premium SSD): ~$19/mês por disco
- **2 VMs**: 2 × $19 = $38/mês
- **4 VMs**: 4 × $19 = $76/mês

---

### 2. ⚖️ Load Balancer

**Azure Load Balancer Standard**
- **Custo fixo**: ~$25/mês
- **Processamento de dados**: ~$0.005/GB
- **Regras**: $0.025 por regra/hora

**Estimativa Mensal**:
- Custo fixo: $25/mês
- 1 regra: 1 × $0.025 × 730h = $18.25/mês
- 100 GB tráfego: 100 × $0.005 = $0.50/mês
- **TOTAL Load Balancer**: ~$44/mês

---

### 3. 🌐 Public IP Address

**Standard Public IP**
- **Custo**: ~$3.65/mês (IP estático)
- **Primeira IP**: Incluída com Load Balancer
- **TOTAL**: ~$4/mês

---

### 4. 🌍 App Service (API de Monitoramento)

#### App Service Plan

**P1v3 (Recomendado para Produção)**
- **Especificações**: 2 vCPUs, 8 GB RAM
- **Preço**: ~$146/mês
- **Inclui**: Auto-scaling, slots de deployment, custom domains

**B3 (Alternativa Econômica)**
- **Especificações**: 2 vCPUs, 7 GB RAM
- **Preço**: ~$109/mês
- **Limitações**: Sem auto-scaling avançado

**F1 (Gratuito - Desenvolvimento)**
- **Especificações**: Limitado, 1 GB RAM
- **Preço**: $0/mês ✅
- **Limitações**: Não recomendado para produção

**Recomendação**:
- Desenvolvimento: F1 (Grátis) ou B1 ($13/mês)
- Produção: P1v3 ($146/mês)

---

### 5. 📊 Log Analytics Workspace

**Ingestão de Dados**
- **Primeiros 5 GB/dia**: GRÁTIS ✅
- **Acima de 5 GB/dia**: $2.76/GB

**Retenção de Dados**
- **Primeiros 31 dias**: GRÁTIS ✅
- **31-730 dias**: $0.12/GB/mês

**Estimativa para VMSS Monitoring**:
- 2-4 VMs geram: ~1-3 GB/dia de logs
- **Custo**: $0/mês (dentro do free tier) ✅

Com 10 VMs ou ambiente muito verbose:
- ~8 GB/dia = 3 GB extras × 30 dias × $2.76 = ~$248/mês

**Estimativa Típica**: $0-50/mês

---

### 6. 📈 Application Insights

**Ingestão de Dados**
- **Primeiros 5 GB/mês**: GRÁTIS ✅
- **Acima de 5 GB/mês**: $2.76/GB

**Estimativa**:
- API com tráfego moderado: ~2-4 GB/mês
- **Custo**: $0/mês (dentro do free tier) ✅

Com muito tráfego (1000+ req/min):
- ~10 GB/mês = 5 GB extras × $2.76 = ~$14/mês

**Estimativa Típica**: $0-20/mês

---

### 7. 🔔 Azure Monitor - Alertas

**Metric Alerts**
- **Primeiros 10 alertas**: GRÁTIS ✅
- **Alertas adicionais**: $0.10/alerta/mês

**Solução inclui 2 alertas** (CPU e Memória):
- **Custo**: $0/mês ✅

**Estimativa**: $0-5/mês

---

### 8. 💾 Armazenamento (Storage Account)

**Diagnósticos e Logs** (se configurado)
- **Armazenamento**: ~$0.02/GB/mês
- **Transações**: ~$0.10/10k transações

**Estimativa**: ~$5-15/mês

---

### 9. 🌐 Bandwidth (Saída de Dados)

**Primeira 100 GB/mês**: GRÁTIS ✅
**Acima de 100 GB**: $0.087/GB

**API com monitoramento leve**:
- ~20-50 GB/mês de saída
- **Custo**: $0/mês ✅

**Estimativa Típica**: $0-10/mês

---

## 💰 Cenários Detalhados de Custo

### 🧪 Cenário 1: Desenvolvimento/Teste

```
RECURSOS:
- VMSS: 2 VMs × Standard_D2s_v3         = $140/mês
  └─ Discos Premium SSD (2×)            = $38/mês
- Load Balancer Standard                = $44/mês
- Public IP                             = $4/mês
- App Service Plan F1 (Grátis)          = $0/mês
- Log Analytics (< 5 GB/dia)            = $0/mês
- Application Insights (< 5 GB/mês)     = $0/mês
- Alertas (2 alertas)                   = $0/mês
- Storage Account                       = $5/mês
- Bandwidth (< 100 GB)                  = $0/mês

SUBTOTAL:                               = $231/mês

COM RESERVED INSTANCES (1 ano):
- VMSS: 2 × $45                         = $90/mês
- Discos: 2 × $19                       = $38/mês
- Resto igual                           = $53/mês
TOTAL COM RI:                           = $181/mês ✅ ECONOMIA: $50/mês
```

**💡 Dica**: Use App Service F1 grátis para dev/test!

---

### 🏢 Cenário 2: Produção Pequena (Startup/SMB)

```
RECURSOS:
- VMSS: 3 VMs × Standard_D2s_v3         = $210/mês
  └─ Discos Premium SSD (3×)            = $57/mês
- Load Balancer Standard                = $44/mês
- Public IP                             = $4/mês
- App Service Plan B3                   = $109/mês
- Log Analytics (2-3 GB/dia)            = $0/mês
- Application Insights (3 GB/mês)       = $0/mês
- Alertas (2 alertas)                   = $0/mês
- Storage Account                       = $10/mês
- Bandwidth (50 GB)                     = $0/mês

SUBTOTAL:                               = $434/mês

COM RESERVED INSTANCES (1 ano):
- VMSS: 3 × $45                         = $135/mês
- Discos: 3 × $19                       = $57/mês
- App Service B3                        = $109/mês
- Resto                                 = $58/mês
TOTAL COM RI:                           = $359/mês ✅ ECONOMIA: $75/mês
```

---

### 🏭 Cenário 3: Produção Média (Empresa)

```
RECURSOS:
- VMSS: 5 VMs × Standard_D2s_v3         = $350/mês
  └─ Discos Premium SSD (5×)            = $95/mês
- Load Balancer Standard                = $44/mês
- Public IP                             = $4/mês
- App Service Plan P1v3                 = $146/mês
- Log Analytics (4 GB/dia)              = $0/mês
- Application Insights (5 GB/mês)       = $0/mês
- Alertas (2 alertas)                   = $0/mês
- Storage Account                       = $15/mês
- Bandwidth (80 GB)                     = $0/mês

SUBTOTAL:                               = $654/mês

COM RESERVED INSTANCES (1 ano):
- VMSS: 5 × $45                         = $225/mês
- Discos: 5 × $19                       = $95/mês
- App Service P1v3                      = $146/mês
- Resto                                 = $63/mês
TOTAL COM RI:                           = $529/mês ✅ ECONOMIA: $125/mês
```

---

### 🏢 Cenário 4: Produção Grande (Enterprise)

```
RECURSOS:
- VMSS: 10 VMs × Standard_D2s_v3        = $700/mês
  └─ Discos Premium SSD (10×)           = $190/mês
- Load Balancer Standard                = $44/mês
- Public IP                             = $4/mês
- App Service Plan P2v3 (4 cores)       = $292/mês
- Log Analytics (8 GB/dia = 3 GB extra) = $248/mês
- Application Insights (10 GB/mês)      = $14/mês
- Alertas (5 alertas)                   = $0/mês
- Storage Account                       = $25/mês
- Bandwidth (150 GB)                    = $4/mês

SUBTOTAL:                               = $1.521/mês

COM RESERVED INSTANCES (3 anos):
- VMSS: 10 × $31                        = $310/mês
- Discos: 10 × $19                      = $190/mês
- App Service P2v3                      = $292/mês
- Log Analytics                         = $248/mês
- Resto                                 = $47/mês
TOTAL COM RI:                           = $1.087/mês ✅ ECONOMIA: $434/mês
```

---

## 💡 Dicas para Reduzir Custos

### 1. ✅ Use Reserved Instances (VMs)

**Economia**: 36-56% no custo de VMs
```
2 VMs sem RI: $140/mês
2 VMs com RI 1 ano: $90/mês → ECONOMIA: $50/mês ($600/ano)
2 VMs com RI 3 anos: $62/mês → ECONOMIA: $78/mês ($936/ano)
```

**Quando usar**:
- Ambiente de produção estável
- VMs que rodam 24/7
- Compromisso de 1 ou 3 anos

---

### 2. ✅ Configure Auto-Shutdown para Dev/Test

**Economia**: 50-75% em ambientes não-produção
```
VMs ligadas 24/7: $140/mês
VMs ligadas 8h/dia (business hours): $47/mês → ECONOMIA: $93/mês
```

**Como fazer**:
```bash
az vmss update \
  --resource-group rg-vmss-monitoring \
  --name vmss-monitoring \
  --set "scheduledEventsProfile.terminateNotificationProfile.enable=true"
```

---

### 3. ✅ Use App Service Gratuito para Dev/Test

**Economia**: $109-146/mês
```
App Service P1v3 (Produção): $146/mês
App Service F1 (Dev/Test): $0/mês → ECONOMIA: $146/mês
```

**Limitação**: F1 é limitado, use apenas para testes

---

### 4. ✅ Otimize Log Retention

**Economia**: Até $200/mês em ambientes grandes
```
Retenção 90 dias: $248/mês
Retenção 31 dias: $0/mês → ECONOMIA: $248/mês
```

**Configurar**:
```bash
az monitor log-analytics workspace update \
  --resource-group rg-vmss-monitoring \
  --workspace-name law-vmss-monitoring \
  --retention-time 31
```

---

### 5. ✅ Use VMs Spot para Cargas Não-Críticas

**Economia**: Até 90% no custo de VMs
```
Standard_D2s_v3 normal: $70/mês
Standard_D2s_v3 Spot: $7-20/mês → ECONOMIA: até $63/mês
```

**⚠️ Cuidado**: VMs Spot podem ser desalocadas a qualquer momento

---

### 6. ✅ Reduza o Tamanho das VMs (se possível)

**Economia**: 30-50%
```
Standard_D2s_v3 (2 cores, 8 GB): $70/mês
Standard_B2s (2 cores, 4 GB): $30/mês → ECONOMIA: $40/mês
```

**Quando usar**:
- Cargas leves de trabalho
- Testes e desenvolvimento
- APIs com pouco tráfego

---

### 7. ✅ Use Azure Hybrid Benefit (se tiver licenças)

**Economia**: Até 40% em VMs Windows
```
Windows VM sem Hybrid Benefit: $100/mês
Windows VM com Hybrid Benefit: $60/mês → ECONOMIA: $40/mês
```

**Requer**: Licenças Windows Server com Software Assurance

---

### 8. ✅ Configure Auto-Scaling Agressivo

**Economia**: 20-40%
```
5 VMs constantes: $350/mês
2-5 VMs com auto-scale: $210/mês (média) → ECONOMIA: $140/mês
```

**Regra exemplo**:
```
CPU < 30% por 10 min → Scale down
CPU > 70% por 5 min → Scale up
```

---

### 9. ✅ Monitore e Otimize Continuamente

**Use Azure Cost Management**:
```bash
# Ver custos do resource group
az consumption usage list \
  --resource-group rg-vmss-monitoring \
  --start-date 2025-01-01 \
  --end-date 2025-01-31
```

**Configure Budget Alerts**:
```bash
az consumption budget create \
  --budget-name vmss-monitoring-budget \
  --amount 300 \
  --category Cost \
  --time-grain Monthly
```

---

## 📊 Comparação de Custos por Região

| Região | VM D2s_v3/mês | App Service P1v3/mês |
|--------|---------------|---------------------|
| East US | $70 | $146 |
| West Europe | $77 | $161 |
| Brazil South | $102 (+46%) | $213 (+46%) |
| Southeast Asia | $81 | $169 |

**💡 Dica**: Use East US ou West US para menores custos

---

## 💰 Resumo de Custos Mensais

### Custo por Ambiente

| Ambiente | Sem Otimização | Com Otimização | Economia Mensal |
|----------|----------------|----------------|-----------------|
| **Dev/Test** | $231/mês | $100/mês | $131/mês ✅ |
| **Produção Pequena** | $434/mês | $280/mês | $154/mês ✅ |
| **Produção Média** | $654/mês | $450/mês | $204/mês ✅ |
| **Produção Grande** | $1.521/mês | $1.087/mês | $434/mês ✅ |

### Otimizações Aplicadas:
- ✅ Reserved Instances (1-3 anos)
- ✅ Auto-shutdown para dev/test
- ✅ App Service F1 para desenvolvimento
- ✅ Retenção de logs otimizada (31 dias)
- ✅ Auto-scaling configurado
- ✅ Região com melhor custo-benefício

---

## 🎯 Recomendações por Caso de Uso

### 🧪 Desenvolvimento/POC
**Custo Recomendado**: $100-150/mês
- 2 VMs com auto-shutdown
- App Service F1 (grátis)
- Logs retidos por 31 dias
- **ROI**: Validar solução antes de investir

### 🏢 Startup/Pequena Empresa
**Custo Recomendado**: $280-350/mês
- 3 VMs com RI 1 ano
- App Service B3
- Auto-scaling 2-5 instâncias
- **ROI**: Monitoramento robusto sem grandes custos

### 🏭 Empresa Média
**Custo Recomendado**: $450-600/mês
- 5 VMs com RI 1 ano
- App Service P1v3
- Auto-scaling 3-7 instâncias
- **ROI**: Alta disponibilidade e performance

### 🏢 Enterprise
**Custo Recomendado**: $1.000-1.500/mês
- 10+ VMs com RI 3 anos
- App Service P2v3+
- Multi-região (opcional)
- **ROI**: SLA alto, compliance, escala global

---

## 📅 Custos Anuais (Resumo)

| Cenário | Custo Anual (sem otimização) | Custo Anual (otimizado) | Economia Anual |
|---------|------------------------------|-------------------------|----------------|
| Dev/Test | $2.772 | $1.200 | **$1.572** ✅ |
| Prod Pequena | $5.208 | $3.360 | **$1.848** ✅ |
| Prod Média | $7.848 | $5.400 | **$2.448** ✅ |
| Prod Grande | $18.252 | $13.044 | **$5.208** ✅ |

---

## ⚡ Início com Custo Zero (Free Tier)

É possível testar a solução **SEM CUSTOS** iniciais:

1. **Azure Free Account**: $200 créditos por 30 dias
2. **App Service F1**: Grátis permanentemente
3. **Log Analytics**: 5 GB/dia grátis
4. **Application Insights**: 5 GB/mês grátis
5. **Alertas**: 10 alertas grátis

**Você pode rodar toda a solução em Dev/Test por 30 dias GRÁTIS!** ✅

---

## 📞 Recursos para Controle de Custos

### Azure Cost Management
- Dashboard: https://portal.azure.com/#blade/Microsoft_Azure_CostManagement/
- Budgets e alertas automáticos
- Recomendações de economia

### Azure Pricing Calculator
- Link: https://azure.microsoft.com/pricing/calculator/
- Simule diferentes cenários
- Compare regiões

### Azure Advisor
- Recomendações automáticas de otimização
- Identifica recursos subutilizados
- Sugere Reserved Instances

---

## ✅ Conclusão

### Custos Realistas

- **Mínimo viável** (Dev): ~$100/mês
- **Produção típica**: ~$400-600/mês
- **Enterprise**: $1.000-2.000/mês

### ROI da Solução

**Economia potencial com monitoramento efetivo**:
- Redução de 30-50% em incidentes
- Otimização de recursos (-20-40% custos de infra)
- Menos downtime = mais receita

**Exemplo**: Se o downtime custa $1.000/hora, prevenir 1 incidente/mês já justifica o investimento!

---

**💡 Comece pequeno, escale conforme necessário!**

*Última atualização: 2025-10-16*
*Preços baseados em Azure East US, USD, pay-as-you-go*
