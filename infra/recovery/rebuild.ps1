param(
    [Parameter(Mandatory = $true)]
    [string]$LearnerPublicIp,
    [string]$SubscriptionId = "1c5ce423-eac3-48db-b9ba-17822ab2f3b8",
    [string]$GitRepository = "https://github.com/corpsman03/azure-architect-305.git",
    [string]$GitRef = "v1.1-module-03-recovery",
    [string]$VmResourceGroup = "AZURE-ARCHITECT",
    [string]$VmLocation = "centralindia",
    [string]$VmName = "azure-app01",
    [string]$VmSize = "Standard_D2as_v5",
    [string]$VmAdminUsername = "azureuser",
    [string]$VmDnsLabel = "azure-app01-learn",
    [string]$WebResourceGroup = "azure-architect-learning-app-2026_group",
    [string]$WebLocation = "westus3",
    [string]$WebAppName = "azure-architect-learning-app-2026",
    [string]$PlanName = "ASP-azurearchitectlearningapp2026gr-a5c5",
    [string]$KeyVaultName = "kv-azure-architect-31dec",
    [string]$EntraAppName = "carved-rock-azure-learning-v1"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    throw "Azure CLI is required. Run this script in Azure Cloud Shell."
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git is required."
}

az account set --subscription $SubscriptionId
$tenantId = az account show --query tenantId --output tsv
$signedInUserId = az ad signed-in-user show --query id --output tsv

az group create --name $VmResourceGroup --location $VmLocation --tags project=carved-rock module=03 environment=learning owner=Manish --output none
az group create --name $WebResourceGroup --location $WebLocation --tags project=carved-rock module=03 environment=learning owner=Manish --output none

$vaultExists = az keyvault show --name $KeyVaultName --output json 2>$null
if (-not $vaultExists) {
    $deletedVault = az keyvault list-deleted --query "[?name=='$KeyVaultName'] | [0].name" --output tsv
    if ($deletedVault) {
        az keyvault recover --name $KeyVaultName --resource-group $VmResourceGroup --location $VmLocation --output none
    }
    else {
        az keyvault create `
            --name $KeyVaultName `
            --resource-group $VmResourceGroup `
            --location $VmLocation `
            --enable-rbac-authorization true `
            --output none
    }
}

$vaultId = az keyvault show --name $KeyVaultName --query id --output tsv
az role assignment create `
    --assignee-object-id $signedInUserId `
    --assignee-principal-type User `
    --role "Key Vault Administrator" `
    --scope $vaultId `
    --output none 2>$null

az network nsg create --resource-group $VmResourceGroup --name "azure-app01-nsg" --location $VmLocation --output none
az network nsg rule create `
    --resource-group $VmResourceGroup `
    --nsg-name "azure-app01-nsg" `
    --name "SSH-learner" `
    --priority 100 `
    --source-address-prefixes $LearnerPublicIp `
    --destination-port-ranges 22 `
    --access Allow `
    --protocol Tcp `
    --output none
az network nsg rule create `
    --resource-group $VmResourceGroup `
    --nsg-name "azure-app01-nsg" `
    --name "HTTPS-learner" `
    --priority 110 `
    --source-address-prefixes $LearnerPublicIp `
    --destination-port-ranges 443 `
    --access Allow `
    --protocol Tcp `
    --output none
az network nsg rule create `
    --resource-group $VmResourceGroup `
    --nsg-name "azure-app01-nsg" `
    --name "Caddy-HTTP-validation" `
    --priority 120 `
    --source-address-prefixes Internet `
    --destination-port-ranges 80 `
    --access Allow `
    --protocol Tcp `
    --output none

az network vnet create `
    --resource-group $VmResourceGroup `
    --name "vnet-centralindia-1" `
    --location $VmLocation `
    --address-prefixes "10.0.0.0/16" `
    --subnet-name "default" `
    --subnet-prefixes "10.0.0.0/24" `
    --output none
az network public-ip create `
    --resource-group $VmResourceGroup `
    --name "azure-app01-ip" `
    --location $VmLocation `
    --sku Standard `
    --allocation-method Static `
    --dns-name $VmDnsLabel `
    --output none
az network nic create `
    --resource-group $VmResourceGroup `
    --name "azure-app01353" `
    --location $VmLocation `
    --vnet-name "vnet-centralindia-1" `
    --subnet "default" `
    --network-security-group "azure-app01-nsg" `
    --public-ip-address "azure-app01-ip" `
    --output none

az vm create `
    --resource-group $VmResourceGroup `
    --name $VmName `
    --location $VmLocation `
    --nics "azure-app01353" `
    --image Ubuntu2404 `
    --size $VmSize `
    --admin-username $VmAdminUsername `
    --generate-ssh-keys `
    --os-disk-size-gb 128 `
    --storage-sku StandardSSD_LRS `
    --tags project=carved-rock module=03 environment=learning owner=Manish `
    --output none

$vmPrincipalId = az vm identity assign `
    --resource-group $VmResourceGroup `
    --name $VmName `
    --query principalId `
    --output tsv

az appservice plan create `
    --resource-group $WebResourceGroup `
    --name $PlanName `
    --location $WebLocation `
    --is-linux `
    --sku F1 `
    --tags project=carved-rock module=03 environment=learning owner=Manish `
    --output none
az webapp create `
    --resource-group $WebResourceGroup `
    --plan $PlanName `
    --name $WebAppName `
    --runtime "PYTHON:3.13" `
    --tags project=carved-rock module=03 environment=learning owner=Manish `
    --output none
$webPrincipalId = az webapp identity assign `
    --resource-group $WebResourceGroup `
    --name $WebAppName `
    --query principalId `
    --output tsv

Start-Sleep -Seconds 30
foreach ($principalId in @($vmPrincipalId, $webPrincipalId)) {
    az role assignment create `
        --assignee-object-id $principalId `
        --assignee-principal-type ServicePrincipal `
        --role "Key Vault Secrets User" `
        --scope $vaultId `
        --output none
}

$entraApp = az ad app list --display-name $EntraAppName --output json |
    ConvertFrom-Json |
    Select-Object -First 1
if (-not $entraApp) {
    $entraApp = az ad app create --display-name $EntraAppName --sign-in-audience AzureADMyOrg --output json | ConvertFrom-Json
}
$clientId = $entraApp.appId
$entraObjectId = $entraApp.id
az ad sp create --id $clientId --output none 2>$null

$vmFqdn = az network public-ip show --resource-group $VmResourceGroup --name "azure-app01-ip" --query dnsSettings.fqdn --output tsv
$webFqdn = az webapp show --resource-group $WebResourceGroup --name $WebAppName --query defaultHostName --output tsv
az ad app update `
    --id $entraObjectId `
    --web-redirect-uris "https://$vmFqdn/auth/callback" "https://$webFqdn/auth/callback" `
    --output none

$clientSecret = az ad app credential reset --id $entraObjectId --display-name "carved-rock-v1-secret" --years 1 --query password --output tsv
$sessionSecret = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(48))
az keyvault secret set --vault-name $KeyVaultName --name "entra-client-secret" --value $clientSecret --output none
az keyvault secret set --vault-name $KeyVaultName --name "flask-session-secret" --value $sessionSecret --output none
Remove-Variable clientSecret, sessionSecret

$bootstrapRawUrl = ($GitRepository -replace "^https://github.com/([^/]+)/([^\\.]+?)(\\.git)?$", "https://raw.githubusercontent.com/`$1/`$2/$GitRef/infra/recovery/vm-bootstrap.sh")
$vmBootstrapCommand = "curl -fsSL '$bootstrapRawUrl' | bash -s -- '$GitRepository' '$GitRef' '$tenantId' '$clientId' '$vmFqdn' '$KeyVaultName' '$VmAdminUsername' '$VmName' 'flask-session-secret'"
az vm run-command invoke `
    --resource-group $VmResourceGroup `
    --name $VmName `
    --command-id RunShellScript `
    --scripts $vmBootstrapCommand `
    --output none

$repoRoot = git -C $PSScriptRoot rev-parse --show-toplevel
$archive = Join-Path ([IO.Path]::GetTempPath()) "carved-rock-$GitRef.zip"
git -C $repoRoot archive --format=zip --output=$archive "${GitRef}:carved-rock"
az webapp deployment source config-zip `
    --resource-group $WebResourceGroup `
    --name $WebAppName `
    --src $archive `
    --output none
Remove-Item $archive -Force

az webapp config set `
    --resource-group $WebResourceGroup `
    --name $WebAppName `
    --startup-file "gunicorn --bind=0.0.0.0:8000 --workers 1 --preload --timeout 120 app:app" `
    --output none
az webapp config appsettings set `
    --resource-group $WebResourceGroup `
    --name $WebAppName `
    --settings `
        SSO_ENABLED=true `
        ENTRA_TENANT_ID=$tenantId `
        ENTRA_CLIENT_ID=$clientId `
        ENTRA_REDIRECT_URI="https://$webFqdn/auth/callback" `
        PUBLIC_BASE_URL="https://$webFqdn" `
        KEY_VAULT_NAME=$KeyVaultName `
        KEY_VAULT_SECRET_NAME=entra-client-secret `
        KEY_VAULT_SESSION_SECRET_NAME=flask-session-secret `
        WEBSITES_PORT=8000 `
        WEB_CONCURRENCY=1 `
    --output none
az webapp restart --resource-group $WebResourceGroup --name $WebAppName --output none

Start-Sleep -Seconds 90
az network nsg rule delete `
    --resource-group $VmResourceGroup `
    --nsg-name "azure-app01-nsg" `
    --name "Caddy-HTTP-validation" `
    --output none

Write-Host "VM endpoint: https://$vmFqdn/"
Write-Host "Web App endpoint: https://$webFqdn/"
Write-Host "Validate health before declaring the rebuild complete."
Write-Host "VM:     https://$vmFqdn/healthz"
Write-Host "Web:    https://$webFqdn/healthz"
Write-Host "Admin:  open /admin/dashboard and approve Entra consent if prompted."
