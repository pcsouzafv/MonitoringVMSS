# Guia de Início Rápido - VMSS Monitoring

## 🚀 5 Minutos para Começar

### Opção 1: Teste Local (Desenvolvimento)

```bash
# 1. Navegue até a pasta
cd VMSS-Monitoring-Solution/backend

# 2. Configure credenciais Azure
cp .env.example .env
# Edite .env e adicione seu AZURE_SUBSCRIPTION_ID

# 3. Instale dependências
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Execute
python app.py
```

**Teste**:
```bash
curl http://localhost:8000/healthz
```

---

### Opção 2: Deploy Azure (Produção)

```bash
# 1. Login no Azure
az login

# 2. Deploy Infraestrutura VMSS
cd scripts
chmod +x deploy-vmss.sh
./deploy-vmss.sh

# 3. Deploy App Service
chmod +x deploy-app-service.sh
./deploy-app-service.sh
```

Aguarde ~10 minutos e acesse:
```
https://your-app-name.azurewebsites.net/docs
```

---

## 📝 Configuração Mínima (.env)

```env
AZURE_SUBSCRIPTION_ID=your-subscription-id-here
```

---

## 🧪 Primeiro Teste

### Local
```bash
curl "http://localhost:8000/api/monitoring/vmss/my-rg/my-vmss"
```

### Produção
```bash
curl "https://your-app.azurewebsites.net/api/monitoring/vmss/my-rg/my-vmss"
```

---

## 📚 Próximos Passos

1. Leia o [README.md](README.md) completo
2. Consulte [VMSS_MONITORING_GUIDE.md](docs/VMSS_MONITORING_GUIDE.md)
3. Execute os exemplos em `/examples`
4. Configure alertas no Azure Monitor

---

## ❓ Problemas?

**Erro de autenticação?**
```bash
az login
```

**Subscription não configurado?**
```bash
export AZURE_SUBSCRIPTION_ID=your-id
```

**Porta 8000 em uso?**
```bash
export API_PORT=8080
python app.py
```

---

**Pronto! Você está monitorando VMSS! 🎉**
