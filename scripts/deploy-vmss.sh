#!/bin/bash
# Deploy VMSS Infrastructure to Azure
# This script deploys the VMSS monitoring infrastructure using Azure Bicep

set -e

echo "========================================="
echo "Azure VMSS Monitoring - Infrastructure Deployment"
echo "========================================="

# Configuration
RESOURCE_GROUP=${RESOURCE_GROUP:-"rg-vmss-monitoring"}
LOCATION=${LOCATION:-"eastus"}
VMSS_NAME=${VMSS_NAME:-"vmss-monitoring"}
ADMIN_USERNAME=${ADMIN_USERNAME:-"azureuser"}
SUBSCRIPTION_ID=${AZURE_SUBSCRIPTION_ID}

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "Error: Azure CLI is not installed. Please install it first."
    echo "https://docs.microsoft.com/cli/azure/install-azure-cli"
    exit 1
fi

# Check if logged in
echo "Checking Azure login status..."
az account show > /dev/null 2>&1 || {
    echo "Not logged in to Azure. Logging in..."
    az login
}

# Set subscription if provided
if [ -n "$SUBSCRIPTION_ID" ]; then
    echo "Setting subscription to: $SUBSCRIPTION_ID"
    az account set --subscription "$SUBSCRIPTION_ID"
fi

# Get current subscription
CURRENT_SUB=$(az account show --query id -o tsv)
echo "Using subscription: $CURRENT_SUB"

# Prompt for admin password
read -s -p "Enter admin password for VMSS instances: " ADMIN_PASSWORD
echo ""

# Validate password
if [ -z "$ADMIN_PASSWORD" ]; then
    echo "Error: Password cannot be empty"
    exit 1
fi

# Create resource group if it doesn't exist
echo "Creating resource group: $RESOURCE_GROUP in $LOCATION..."
az group create \
    --name "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --output table

# Create Log Analytics Workspace
echo "Creating Log Analytics Workspace..."
WORKSPACE_NAME="law-${VMSS_NAME}"
az monitor log-analytics workspace create \
    --resource-group "$RESOURCE_GROUP" \
    --workspace-name "$WORKSPACE_NAME" \
    --location "$LOCATION" \
    --output table

WORKSPACE_ID=$(az monitor log-analytics workspace show \
    --resource-group "$RESOURCE_GROUP" \
    --workspace-name "$WORKSPACE_NAME" \
    --query id -o tsv)

echo "Log Analytics Workspace ID: $WORKSPACE_ID"

# Create Virtual Network
echo "Creating Virtual Network..."
VNET_NAME="vnet-${VMSS_NAME}"
az network vnet create \
    --resource-group "$RESOURCE_GROUP" \
    --name "$VNET_NAME" \
    --address-prefix 10.0.0.0/16 \
    --subnet-name default \
    --subnet-prefix 10.0.1.0/24 \
    --location "$LOCATION" \
    --output table

SUBNET_ID=$(az network vnet subnet show \
    --resource-group "$RESOURCE_GROUP" \
    --vnet-name "$VNET_NAME" \
    --name default \
    --query id -o tsv)

echo "Subnet ID: $SUBNET_ID"

# Deploy VMSS using Bicep
echo "Deploying VMSS infrastructure..."
az deployment group create \
    --resource-group "$RESOURCE_GROUP" \
    --template-file ../infrastructure/vmss-monitoring.bicep \
    --parameters \
        vmssName="$VMSS_NAME" \
        location="$LOCATION" \
        adminUsername="$ADMIN_USERNAME" \
        adminPassword="$ADMIN_PASSWORD" \
        logAnalyticsWorkspaceId="$WORKSPACE_ID" \
        subnetId="$SUBNET_ID" \
        enableZoneRedundancy=false \
    --output table

# Get deployment outputs
echo "Getting deployment information..."
VMSS_ID=$(az vmss show \
    --resource-group "$RESOURCE_GROUP" \
    --name "$VMSS_NAME" \
    --query id -o tsv)

LB_PUBLIC_IP=$(az deployment group show \
    --resource-group "$RESOURCE_GROUP" \
    --name vmss-monitoring \
    --query properties.outputs.publicIPAddress.value -o tsv)

echo ""
echo "========================================="
echo "Deployment Complete!"
echo "========================================="
echo "Resource Group: $RESOURCE_GROUP"
echo "VMSS Name: $VMSS_NAME"
echo "VMSS ID: $VMSS_ID"
echo "Load Balancer Public IP: $LB_PUBLIC_IP"
echo ""
echo "Next steps:"
echo "1. Wait for VMSS instances to provision (5-10 minutes)"
echo "2. Deploy the monitoring API application"
echo "3. Configure environment variables with:"
echo "   AZURE_SUBSCRIPTION_ID=$CURRENT_SUB"
echo ""
