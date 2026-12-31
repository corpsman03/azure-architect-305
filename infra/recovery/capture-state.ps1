param(
    [string]$OutputPath = (Join-Path $PSScriptRoot "azure-live-state.snapshot.json"),
    [string]$VmResourceGroup = "AZURE-ARCHITECT",
    [string]$VmName = "azure-app01",
    [string]$WebResourceGroup = "azure-architect-learning-app-2026_group",
    [string]$WebAppName = "azure-architect-learning-app-2026",
    [string]$KeyVaultName = "kv-azure-architect-31dec",
    [string]$EntraAppName = "carved-rock-azure-learning-v1"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    throw "Azure CLI is required. Run this script in Azure Cloud Shell or install Azure CLI."
}

$account = az account show --output json | ConvertFrom-Json
$vm = az vm show --resource-group $VmResourceGroup --name $VmName --output json | ConvertFrom-Json
$vmIdentity = az vm identity show --resource-group $VmResourceGroup --name $VmName --output json | ConvertFrom-Json
$publicIpId = $vm.networkProfile.networkInterfaces[0].id
$publicIp = az network public-ip list --resource-group $VmResourceGroup --output json |
    ConvertFrom-Json |
    Where-Object { $_.ipConfiguration.id -like "*/virtualMachines/*" -or $_.name -eq "azure-app01-ip" } |
    Select-Object -First 1
$disk = az disk show --ids $vm.storageProfile.osDisk.managedDisk.id --output json | ConvertFrom-Json
$webApp = az webapp show --resource-group $WebResourceGroup --name $WebAppName --output json | ConvertFrom-Json
$webIdentity = az webapp identity show --resource-group $WebResourceGroup --name $WebAppName --output json | ConvertFrom-Json
$webPlan = az appservice plan show --ids $webApp.serverFarmId --output json | ConvertFrom-Json
$webSettings = az webapp config appsettings list --resource-group $WebResourceGroup --name $WebAppName --output json |
    ConvertFrom-Json |
    Where-Object {
        $_.name -notmatch "(secret|password|key|connection)"
    } |
    ForEach-Object {
        [ordered]@{
            name = $_.name
            value = $_.value
        }
    }
$vault = az keyvault show --name $KeyVaultName --output json | ConvertFrom-Json
$secretNames = az keyvault secret list --vault-name $KeyVaultName --query "[].name" --output json | ConvertFrom-Json
$entraApps = az ad app list --display-name $EntraAppName --output json | ConvertFrom-Json
$resources = @(
    az resource list --output json |
        ConvertFrom-Json |
        ForEach-Object {
            [ordered]@{
                name = $_.name
                type = $_.type
                resourceGroup = $_.resourceGroup
                location = $_.location
            }
        }
)

$snapshot = [ordered]@{
    capturedAt = (Get-Date).ToString("o")
    warning = "This file is deliberately limited to non-secret metadata. Secret values are not exported."
    account = [ordered]@{
        subscriptionId = $account.id
        subscriptionName = $account.name
        tenantId = $account.tenantId
    }
    vm = [ordered]@{
        name = $vm.name
        resourceGroup = $vm.resourceGroup
        location = $vm.location
        size = $vm.hardwareProfile.vmSize
        image = $vm.storageProfile.imageReference
        adminUsername = $vm.osProfile.adminUsername
        identityPrincipalId = $vmIdentity.principalId
        osDisk = [ordered]@{
            name = $disk.name
            sizeGiB = $disk.diskSizeGb
            sku = $disk.sku.name
        }
        publicIp = [ordered]@{
            name = $publicIp.name
            sku = $publicIp.sku.name
            allocationMethod = $publicIp.publicIPAllocationMethod
            fqdn = $publicIp.dnsSettings.fqdn
            dnsLabel = $publicIp.dnsSettings.domainNameLabel
        }
    }
    webApp = [ordered]@{
        name = $webApp.name
        resourceGroup = $webApp.resourceGroup
        location = $webApp.location
        defaultHostName = $webApp.defaultHostName
        identityPrincipalId = $webIdentity.principalId
        planSku = $webPlan.sku.name
        appSettings = $webSettings
    }
    keyVault = [ordered]@{
        name = $vault.name
        resourceGroup = $vault.resourceGroup
        uri = $vault.properties.vaultUri
        sku = $vault.properties.sku.name
        secretNames = $secretNames
    }
    entraApplications = @(
        $entraApps | ForEach-Object {
            [ordered]@{
                displayName = $_.displayName
                appId = $_.appId
                objectId = $_.id
                signInAudience = $_.signInAudience
                redirectUris = $_.web.redirectUris
            }
        }
    )
    resources = $resources
}

$snapshot |
    ConvertTo-Json -Depth 20 |
    Set-Content -Path $OutputPath -Encoding utf8

Write-Host "Non-secret state captured at $OutputPath"
Write-Host "Review the file before committing it. It intentionally contains no secret values."
