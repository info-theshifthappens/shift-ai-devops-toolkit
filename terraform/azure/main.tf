terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}
provider "azurerm" {
  features {}
}
variable "resource_group_name" {
  type    = string
  default = "rg-shift-toolkit"
}
variable "location" {
  type    = string
  default = "Central India"
}
variable "storage_account_name" {
  type = string
}
resource "azurerm_resource_group" "artifacts" {
  name     = var.resource_group_name
  location = var.location
}
resource "azurerm_storage_account" "artifacts" {
  name                            = var.storage_account_name
  resource_group_name             = azurerm_resource_group.artifacts.name
  location                        = azurerm_resource_group.artifacts.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  https_traffic_only_enabled      = true
}
resource "azurerm_storage_container" "artifacts" {
  name                  = "artifacts"
  storage_account_id    = azurerm_storage_account.artifacts.id
  container_access_type = "private"
}
output "storage_account_name" {
  value = azurerm_storage_account.artifacts.name
}
output "container_name" {
  value = azurerm_storage_container.artifacts.name
}
