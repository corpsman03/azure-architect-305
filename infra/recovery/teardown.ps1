param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("DELETE ALL")]
    [string]$Confirmation,
    [string]$SubscriptionId = "1c5ce423-eac3-48db-b9ba-17822ab2f3b8",
    [string]$VmResourceGroup = "AZURE-ARCHITECT",
    [string]$WebResourceGroup = "azure-architect-learning-app-2026_group",
    [string]$EntraAppName = "carved-rock-azure-learning-v1",
    [switch]$DeleteEntraApplication,
    [switch]$DeleteNetworkWatcherResourceGroup
)

$ErrorActionPreference = "Stop"

if ($Confirmation -ne "DELETE ALL") {
    throw "Deletion was not confirmed."
}

az account set --subscription $SubscriptionId
& (Join-Path $PSScriptRoot "capture-state.ps1") `
    -OutputPath (Join-Path $PSScriptRoot ("pre-delete-state-{0}.json" -f (Get-Date -Format "yyyyMMdd-HHmmss")))

Write-Host "Deleting VM resource group: $VmResourceGroup"
az group delete --name $VmResourceGroup --yes --no-wait

Write-Host "Deleting Web App resource group: $WebResourceGroup"
az group delete --name $WebResourceGroup --yes --no-wait

if ($DeleteNetworkWatcherResourceGroup) {
    if (az group exists --name NetworkWatcherRG --output tsv -eq "true") {
        az group delete --name NetworkWatcherRG --yes --no-wait
    }
}

if ($DeleteEntraApplication) {
    $entraAppId = az ad app list --display-name $EntraAppName --query "[0].id" --output tsv
    if ($entraAppId) {
        az ad app delete --id $entraAppId
    }
}

Write-Host "Deletion submitted. Resource groups delete asynchronously."
Write-Host "Key Vault remains recoverable during its soft-delete retention window unless explicitly purged."
Write-Host "Local source, Git history, tags, and recovery files were not deleted."
