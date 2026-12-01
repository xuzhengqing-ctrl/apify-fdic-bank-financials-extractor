US FDIC Bank Financial Intelligence Extractor

Extract structured US bank and savings institution intelligence directly from the official Federal Deposit Insurance Corporation (FDIC) BankFind Suite public JSON API. Supports both the full US FDIC-Insured Institutions Directory with quarterly Call Report summary financials (total assets, deposits, equity capital, YTD net income, ROA, ROE, branch counts, regulators, holding companies, and bank websites) and the official FDIC Bank Failures Tracker. Built for fintech SaaS sales teams, bank M&A advisors, corporate treasury risk analysts, and regulatory researchers.

Key Features

1. Two Intelligence Modes: Switch between Active/Historical FDIC-Insured Banks and the official FDIC Bank Failures list from a single actor.
2. Clean Full-Dollar Financial Normalization: Converts FDIC thousand-dollar figures automatically into whole USD amounts (totalAssetsUsd, totalDepositsUsd, domesticDepositsUsd, equityCapitalUsd, netIncomeUsd) alongside ROA and ROE percentages.
3. Precision Targeting & Direct CERT Lookup: Filter by US state code, bank charter class (National, State Fed Member, State Non-Member, Savings Bank), active status, minimum total assets in millions USD, keyword search, or batch-verify exact FDIC Certificate (CERT) numbers.
4. Fast and Proxy-Free: Queries official federal FDIC JSON endpoints directly with zero API key setup, zero browser overhead, and minimal compute cost.

Common Use Cases

1. Fintech & Banking B2B Lead Generation: Export active community and regional banks filtered by state and asset band (such as $500M to $10B) complete with headquarters addresses, holding companies, and official bank websites.
2. Corporate Treasury & Counterparty Due Diligence: Verify FDIC insurance status, equity capital, deposit volume, ROA/ROE health ratios, and primary federal regulator by bank name or CERT number.
3. Banking Sector Risk Monitoring: Track historical and newly announced US bank failures with asset sizes, deposit volumes, and FDIC estimated resolution costs.

Output Fields

Institutions mode exports: dataType, certNumber, fedRssdId, bankName, isActive, bankClassCode, bankClassLabel, charterAgency, regulator, specialtyGroup, holdingCompany, isMutual, totalAssetsUsd, totalDepositsUsd, domesticDepositsUsd, equityCapitalUsd, netIncomeUsd, roaPct, roePct, domesticBranches, foreignBranches, streetAddress, city, state, stateName, zipCode, county, metroArea, fullAddress, websiteUrl, establishedDate, insuredDate, lastReportDate, dataRunDate, fdicProfileUrl.

Failures mode exports: dataType, certNumber, finNumber, bankName, isActive, bankClassCode, bankClassLabel, regulator, city, state, cityState, failureDate, failureYear, resolutionType, resolutionTypeDetail, transactionType, totalAssetsUsd, totalDepositsUsd, estimatedFdicLossUsd, fdicProfileUrl.
