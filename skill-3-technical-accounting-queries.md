# Skill 3: Technical Accounting Queries

## Overview
Technical accounting queries arise when a specific transaction or instrument does not have an obvious accounting treatment. These require research into authoritative guidance (US GAAP / IFRS) and professional judgment.

## Specific Issue: How to Account for 90-Day Certificates of Deposit (CDs)

### What is a 90-Day CD?
A Certificate of Deposit (CD) is a time deposit held at a financial institution that earns a fixed interest rate over a defined term. A 90-day CD matures in approximately 3 months.

### Classification Under US GAAP

**Balance Sheet Classification:**
- 90-day CDs are typically classified as **Cash Equivalents** under ASC 230 if:
  - They have an original maturity of **3 months or less** from the date of purchase
  - There is no significant risk of change in value
- If the CD was purchased when it had more than 3 months remaining but now has less than 3 months, it is **NOT** a cash equivalent — it should be classified as a **short-term investment**

**Key determination:** The 90-day clock starts at the **date of purchase**, not the maturity date.

### Journal Entries

*At purchase (cash equivalent treatment):*
```
DR  Cash and Cash Equivalents     $X
  CR  Cash (Operating Account)          $X
```

*At purchase (short-term investment treatment):*
```
DR  Short-Term Investments         $X
  CR  Cash                                 $X
```

*Accruing interest monthly:*
```
DR  Accrued Interest Receivable   $X
  CR  Interest Income                     $X
```

*At maturity:*
```
DR  Cash                           $X
  CR  Short-Term Investments              $X
  CR  Accrued Interest Receivable         $X
  CR  Interest Income (if any remaining)  $X
```

### Disclosure Requirements
- Disclose the accounting policy for cash equivalents in the notes to financial statements
- Disclose carrying value and fair value if material
- If classified as held-to-maturity investment, apply amortized cost method

### FDIC Insurance Consideration
- Standard FDIC insurance covers up to **$250,000 per depositor, per institution**
- If CD balances exceed this threshold, document the concentration risk in the risk register
