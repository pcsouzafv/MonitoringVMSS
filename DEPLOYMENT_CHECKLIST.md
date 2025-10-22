# Checklist de Deployment - VMSS Monitoring

Use este checklist para garantir um deployment bem-sucedido.

---

## ✅ Pré-Deployment

### Azure Setup
- [ ] Azure CLI instalado (`az --version`)
- [ ] Login realizado (`az login`)
- [ ] Subscription correta selecionada (`az account show`)
- [ ] Permissões adequadas (Owner ou Contributor)

### Ambiente Local
- [ ] Python 3.11+ instalado (`python --version`)
- [ ] Git instalado (opcional)
- [ ] Editor de código (VS Code, etc.)

### Configuração
- [ ] Arquivo `.env` criado a partir de `.env.example`
- [ ] `AZURE_SUBSCRIPTION_ID` configurado
- [ ] Resource Group name definido
- [ ] Região Azure escolhida (ex: eastus, westeurope)

---

## ✅ Deploy Infraestrutura VMSS

### Antes de Executar
- [ ] Script `deploy-vmss.sh` tem permissão de execução
- [ ] Variáveis de ambiente exportadas (opcional):
  - [ ] `RESOURCE_GROUP`
  - [ ] `LOCATION`
  - [ ] `VMSS_NAME`

### Executar Deploy
```bash
cd scripts
./deploy-vmss.sh
```

### Verificar
- [ ] Resource Group criado
- [ ] Log Analytics Workspace criado
- [ ] Virtual Network criada
- [ ] VMSS criado com instâncias
- [ ] Load Balancer configurado
- [ ] Auto-scale settings aplicadas
- [ ] Alertas configurados

### Validação
```bash
# Verificar VMSS
az vmss list --resource-group rg-vmss-monitoring --output table

# Verificar instâncias
az vmss list-instances --resource-group rg-vmss-monitoring --name vmss-monitoring --output table

# Verificar alertas
az monitor metrics alert list --resource-group rg-vmss-monitoring --output table
```

- [ ] VMSS está em estado "Succeeded"
- [ ] Instâncias estão "Running"
- [ ] Azure Monitor Agent instalado

---

## ✅ Deploy App Service

### Antes de Executar
- [ ] Script `deploy-app-service.sh` tem permissão de execução
- [ ] Código testado localmente
- [ ] Variáveis de ambiente exportadas (opcional):
  - [ ] `APP_NAME`
  - [ ] `APP_PLAN`

### Executar Deploy
```bash
./deploy-app-service.sh
```

### Verificar
- [ ] App Service Plan criado (SKU: P1v3)
- [ ] Web App criada
- [ ] Managed Identity habilitada
- [ ] Roles atribuídas (Reader, Monitoring Reader)
- [ ] Application Settings configuradas
- [ ] Código deployado com sucesso

### Validação
```bash
# Obter URL do app
APP_URL=$(az webapp show --name your-app-name --resource-group rg-vmss-monitoring --query defaultHostName -o tsv)

# Testar health check
curl https://$APP_URL/healthz

# Testar endpoint de monitoramento
curl "https://$APP_URL/api/monitoring/vmss/rg-vmss-monitoring/vmss-monitoring"
```

- [ ] Health check retorna status 200
- [ ] Endpoint de monitoramento retorna dados
- [ ] Swagger UI acessível em `/docs`

---

## ✅ Pós-Deployment

### Configuração Adicional
- [ ] Application Insights configurado (opcional)
- [ ] Action Groups para alertas criados
- [ ] Emails/webhooks de notificação configurados
- [ ] CORS origins ajustados para produção

### Segurança
- [ ] Managed Identity testada
- [ ] Credenciais não estão hardcoded
- [ ] HTTPS enforced no App Service
- [ ] Network Security Groups revisados (se aplicável)

### Monitoramento
- [ ] Logs do App Service funcionando
  ```bash
  az webapp log tail --name your-app-name --resource-group rg-vmss-monitoring
  ```
- [ ] Application Insights recebendo telemetria
- [ ] Alertas de CPU/Memória funcionando
- [ ] Dashboards criados (opcional)

### Testes Funcionais
- [ ] Monitoramento retorna dados corretos
- [ ] Métricas de CPU sendo coletadas
- [ ] Métricas de memória sendo coletadas
- [ ] Portal checks funcionando
- [ ] Thresholds sendo respeitados
- [ ] Health status calculado corretamente

### Testes de Integração
- [ ] API acessível via internet
- [ ] Rate limiting não está bloqueando
- [ ] Timeout adequado para métricas
- [ ] Respostas em formato JSON válido

---

## ✅ Documentação

- [ ] README.md revisado
- [ ] Documentação de API atualizada
- [ ] Credenciais documentadas (Azure Key Vault)
- [ ] Runbook de troubleshooting criado
- [ ] Contatos de suporte definidos

---

## ✅ Backup e Disaster Recovery

- [ ] Código versionado em Git
- [ ] Templates Bicep salvos
- [ ] Scripts de deployment salvos
- [ ] Configurações documentadas
- [ ] Plano de rollback definido

---

## 🚨 Troubleshooting Rápido

### Problema: API não responde
```bash
# Verificar status do app
az webapp show --name your-app-name --resource-group rg-vmss-monitoring --query state

# Reiniciar app
az webapp restart --name your-app-name --resource-group rg-vmss-monitoring

# Ver logs
az webapp log tail --name your-app-name --resource-group rg-vmss-monitoring
```

### Problema: Métricas não aparecem
```bash
# Verificar extensões do VMSS
az vmss extension list --resource-group rg-vmss-monitoring --vmss-name vmss-monitoring

# Verificar Log Analytics
az monitor log-analytics workspace show --resource-group rg-vmss-monitoring --workspace-name law-vmss-monitoring
```

### Problema: Permissões negadas
```bash
# Verificar identity
IDENTITY_ID=$(az webapp identity show --name your-app-name --resource-group rg-vmss-monitoring --query principalId -o tsv)

# Listar roles
az role assignment list --assignee $IDENTITY_ID --output table

# Adicionar role se necessário
az role assignment create --assignee $IDENTITY_ID --role "Monitoring Reader" --scope /subscriptions/your-sub-id
```

---

## 📞 Suporte

Se encontrar problemas:

1. ✅ Verifique este checklist novamente
2. 📖 Consulte [VMSS_MONITORING_GUIDE.md](docs/VMSS_MONITORING_GUIDE.md)
3. 🔍 Verifique logs: `az webapp log tail`
4. 🐛 Execute testes: `./run-tests.sh`

---

## ✨ Deployment Completo!

Quando todos os itens estiverem marcados:

✅ Infraestrutura deployada
✅ Aplicação rodando
✅ Monitoramento ativo
✅ Alertas configurados
✅ Documentação completa

**Parabéns! Seu sistema de monitoramento VMSS está em produção!** 🎉

---

**Data do Deployment**: _________________

**Responsável**: _________________

**Versão**: 1.0.0
