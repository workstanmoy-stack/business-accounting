# 💼 Business Accounting System

A simple, practical web-based accounting system designed for small businesses to manage their day-to-day financial operations.

The application provides a centralized place to manage business accounts, customers, vendors, invoices, expenses, payments, transactions, and financial reports.

---

## ✨ Overview

Managing business finances often involves keeping track of multiple things at once:

- Bank and cash balances
- Customer invoices
- Customer payments
- Business expenses
- Vendor payments
- Income and expenses
- Outstanding receivables
- Financial reports

This project brings these workflows together into one simple accounting application.

It is intentionally designed as a **small-business accounting MVP** rather than an enterprise accounting platform.

---

# 🎯 Use Case

The software can be used by a small company where an owner, accountant, or authorized employee needs to record and monitor financial activity.

### Example company

Imagine a small web development company.

The company has:

- An HDFC Bank account
- A cash account
- Several customers
- Several vendors
- Website development income
- Office and software expenses

The accounting system can be used to manage the complete financial workflow.

---

# 🔄 Application Workflow

The overall workflow looks like this:

```text
                         ┌──────────────┐
                         │     LOGIN    │
                         └──────┬───────┘
                                │
                                ▼
                     ┌────────────────────┐
                     │   BUSINESS SETUP   │
                     └─────────┬──────────┘
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
             ▼                 ▼                 ▼
       ┌───────────┐     ┌───────────┐     ┌───────────┐
       │ Accounts  │     │ Categories│     │ Customers │
       └─────┬─────┘     └───────────┘     └─────┬─────┘
             │                                   │
             │                                   ▼
             │                             ┌───────────┐
             │                             │ Invoices  │
             │                             └─────┬─────┘
             │                                   │
             │                                   ▼
             │                             ┌───────────┐
             │                             │ Payments  │
             │                             └─────┬─────┘
             │                                   │
             │                                   ▼
             │                            Money Received
             │
             │
             ▼
       ┌────────────┐
       │ Transactions│
       └─────┬──────┘
             │
             │
       ┌─────┴──────┐
       │            │
       ▼            ▼
 ┌───────────┐ ┌───────────┐
 │  Income   │ │  Expenses │
 └───────────┘ └─────┬─────┘
                     │
                     ▼
                ┌──────────┐
                │ Payments │
                └────┬─────┘
                     │
                     ▼
                Money Spent

                     │
                     ▼
             ┌────────────────┐
             │     REPORTS    │
             ├────────────────┤
             │ Profit & Loss  │
             │ Cash Flow      │
             │ Receivables    │
             │ Payables       │
             │ Statements     │
             └────────────────┘
