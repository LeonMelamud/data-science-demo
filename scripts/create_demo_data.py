#!/usr/bin/env python3
"""Generate the demo Excel data dictionary file."""
import os
import openpyxl

os.makedirs("tests/example/data", exist_ok=True)

wb = openpyxl.Workbook()

# === Tables Dictionary ===
ws1 = wb.active
ws1.title = "Tables Dictionary"
ws1.append(["Table Name", "Description", "Sample File name"])
ws1.append(["Customer", "Customer master data with KYC information", "customer_data.csv"])
ws1.append(["ActivityHist", "Historical transaction activity records", "activity_hist.csv"])
ws1.append(["CountryRisk", "Country risk level classifications", "country_risk.csv"])
ws1.append(["ProhibitedCountries", "List of prohibited/sanctioned countries", "prohibited_countries.csv"])
ws1.append(["TransactionTypes", "Transaction type code mappings", "transaction_types.csv"])
ws1.append(["CryptoKeywords", "Keywords indicating cryptocurrency activity", "crypto_keywords.csv"])

# === Data Dictionary ===
ws2 = wb.create_sheet("Data Dictionary")
ws2.append(["Table Name", "Column Name", "Data Type", "Key Type", "References To", "Format", "Description", "Valid Values Name"])
# Customer
ws2.append(["Customer", "customer_id", "VARCHAR(50)", "Primary Key", None, None, "Unique customer identifier", None])
ws2.append([None, "full_name", "VARCHAR(200)", None, None, None, "Full legal name of the customer", None])
ws2.append([None, "country_code", "CHAR(3)", "Foreign Key", "CountryRisk.country_code", None, "Country of residence ISO code", "CountryCodes"])
ws2.append([None, "account_type", "VARCHAR(50)", None, None, None, "Type of account held", "AccountTypes"])
ws2.append([None, "risk_score", "DECIMAL(5,2)", None, None, None, "Computed risk score", None])
ws2.append([None, "onboarding_date", "TIMESTAMP", None, None, "yyyy-MM-dd", "Date customer was onboarded", None])
ws2.append([None, "is_active", "VARCHAR(10)", None, None, None, "Whether account is active", "ActiveStatus"])
# ActivityHist
ws2.append(["ActivityHist", "transaction_id", "VARCHAR(50)", "Primary Key", None, None, "Unique transaction identifier", None])
ws2.append([None, "customer_id", "VARCHAR(50)", "Foreign Key", "Customer.customer_id", None, "Customer who performed the transaction", None])
ws2.append([None, "transaction_type", "VARCHAR(20)", "Foreign Key", "TransactionTypes.type_code", None, "Type of transaction", "TransactionTypes"])
ws2.append([None, "amount", "DECIMAL(15,2)", None, None, None, "Transaction amount", None])
ws2.append([None, "currency", "CHAR(3)", None, None, None, "Currency code", "CurrencyCodes"])
ws2.append([None, "transaction_date", "TIMESTAMP", None, None, "yyyy-MM-dd HH:mm:ss", "Date and time of the transaction", None])
ws2.append([None, "counterparty_country", "CHAR(3)", None, None, None, "Country code of counterparty", "CountryCodes"])
ws2.append([None, "description", "VARCHAR(500)", None, None, None, "Free text transaction description", None])
# CountryRisk
ws2.append(["CountryRisk", "country_code", "CHAR(3)", "Primary Key", None, None, "ISO 3166 country code", "CountryCodes"])
ws2.append([None, "country_name", "VARCHAR(100)", None, None, None, "Full country name", None])
ws2.append([None, "risk_level", "VARCHAR(20)", None, None, None, "Risk classification level", "RiskLevels"])
# ProhibitedCountries
ws2.append(["ProhibitedCountries", "country_code", "CHAR(3)", "Primary Key", None, None, "ISO code of prohibited country", "CountryCodes"])
ws2.append([None, "reason", "VARCHAR(200)", None, None, None, "Reason for prohibition", None])
ws2.append([None, "effective_date", "TIMESTAMP", None, None, "yyyy-MM-dd", "Date prohibition became effective", None])
# TransactionTypes
ws2.append(["TransactionTypes", "type_code", "VARCHAR(20)", "Primary Key", None, None, "Transaction type unique code", None])
ws2.append([None, "type_name", "VARCHAR(100)", None, None, None, "Human-readable type name", None])
ws2.append([None, "category", "VARCHAR(50)", None, None, None, "Category grouping", None])
# CryptoKeywords
ws2.append(["CryptoKeywords", "keyword_id", "INTEGER", "Primary Key", None, None, "Unique keyword identifier", None])
ws2.append([None, "keyword", "VARCHAR(100)", None, None, None, "Keyword text to match", None])
ws2.append([None, "severity", "VARCHAR(20)", None, None, None, "Severity level when matched", "RiskLevels"])

# === Valid Values ===
ws3 = wb.create_sheet("Valid Values")
ws3.append(["Valid Values Name", "Value", "Description"])
ws3.append(["CurrencyCodes", "USD", "US Dollar"])
ws3.append([None, "EUR", "Euro"])
ws3.append([None, "GBP", "British Pound"])
ws3.append([None, "CHF", "Swiss Franc"])
ws3.append([None, "ILS", "Israeli Shekel"])
ws3.append(["RiskLevels", "High", "High risk - enhanced monitoring required"])
ws3.append([None, "Medium", "Medium risk - standard monitoring"])
ws3.append([None, "Low", "Low risk - minimal monitoring"])
ws3.append(["AccountTypes", "Personal", "Personal individual account"])
ws3.append([None, "Business", "Business/corporate account"])
ws3.append([None, "Joint", "Joint account with multiple holders"])
ws3.append(["ActiveStatus", "Active", "Account is currently active"])
ws3.append([None, "Inactive", "Account is inactive/dormant"])
ws3.append([None, "Suspended", "Account is suspended pending review"])
ws3.append(["TransactionTypes", "WIRE", "Wire transfer"])
ws3.append([None, "ACH", "Automated Clearing House transfer"])
ws3.append([None, "CASH", "Cash deposit or withdrawal"])
ws3.append([None, "CRYPTO", "Cryptocurrency transaction"])
ws3.append(["CountryCodes", "US", "United States"])
ws3.append([None, "GB", "United Kingdom"])
ws3.append([None, "DE", "Germany"])
ws3.append([None, "IL", "Israel"])
ws3.append([None, "CH", "Switzerland"])
ws3.append([None, "IR", "Iran"])
ws3.append([None, "KP", "North Korea"])

wb.save("tests/example/data/data_dictionary.xlsx")
print("Created tests/example/data/data_dictionary.xlsx")
