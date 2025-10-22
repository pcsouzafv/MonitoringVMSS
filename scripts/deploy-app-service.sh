#!/bin/bash
# Deploy Monitoring API to Azure App Service
# This script creates and deploys the FastAPI application to Azure App Service

set -e

echo "========================================="
echo "Azure VMSS Monitoring - API Deployment"
echo "========================================="

# Configuration
RESOURCE_GROUP=${RESOURCE_GROUP:-"rg-vmss-monitoring"}
LOCATION=${LOCATION:-"eastus"}
APP_NAME=${APP_NAME:-"app-vmss-monitoring-$RANDOM"}
APP_PLAN=${APP_PLAN:-"plan-vmss-monitoring"}
SUBSCRIPTION_ID=${AZURE_SUBSCRIPTION_ID}

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "Error: Azure CLI is not installed"
    exit 1
fi

# Login check
az account show > /dev/null 2>&1 || az login

# Set subscription
if [ -n "$SUBSCRIPTION_ID" ]; then
    az account set --subscription "$SUBSCRIPTION_ID"
fi

CURRENT_SUB=$(az account show --query id -o tsv)
echo "Using subscription: $CURRENT_SUB"

# Create App Service Plan
echo "Creating App Service Plan..."
az appservice plan create \
    --name "$APP_PLAN" \
    --resource-group "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --is-linux \
    --sku P1v3 \
    --output table

# Create Web App
echo "Creating Web App: $APP_NAME..."
az webapp create \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --plan "$APP_PLAN" \
    --runtime "PYTHON:3.11" \
    --output table

# Enable Managed Identity
echo "Enabling System Managed Identity..."
az webapp identity assign \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --output table

IDENTITY_ID=$(az webapp identity show \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query principalId -o tsv)

echo "Managed Identity Principal ID: $IDENTITY_ID"

# Assign Reader role to subscription
echo "Assigning Reader role to Managed Identity..."
az role assignment create \
    --assignee "$IDENTITY_ID" \
    --role "Reader" \
    --scope "/subscriptions/$CURRENT_SUB" \
    --output table

# Assign Monitoring Reader role
echo "Assigning Monitoring Reader role..."
az role assignment create \
    --assignee "$IDENTITY_ID" \
    --role "Monitoring Reader" \
    --scope "/subscriptions/$CURRENT_SUB" \
    --output table

# Configure App Settings
echo "Configuring application settings..."
az webapp config appsettings set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        AZURE_SUBSCRIPTION_ID="$CURRENT_SUB" \
        LOG_LEVEL="INFO" \
        DEFAULT_CPU_THRESHOLD="80.0" \
        DEFAULT_MEMORY_THRESHOLD="85.0" \
        PORTAL_CHECK_TIMEOUT="10" \
        SCM_DO_BUILD_DURING_DEPLOYMENT="true" \
    --output table

# Package and deploy application
echo "Packaging application..."
cd ../backend
zip -r ../app.zip . -x "*.pyc" -x "__pycache__/*" -x "tests/*" -x ".env"

echo "Deploying application..."
az webapp deployment source config-zip \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --src ../app.zip

# Clean up zip file
rm ../app.zip

# Get app URL
APP_URL=$(az webapp show \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query defaultHostName -o tsv)

echo ""
echo "========================================="
echo "Deployment Complete!"
echo "========================================="
echo "App Name: $APP_NAME"
echo "App URL: https://$APP_URL"
echo "Resource Group: $RESOURCE_GROUP"
echo ""
echo "Test your deployment:"
echo "curl https://$APP_URL/healthz"
echo ""
echo "API Documentation:"
echo "https://$APP_URL/docs"
echo ""
