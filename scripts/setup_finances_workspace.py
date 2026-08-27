"""Setup and Provision the Finances Hub & Relational Databases in Notion.

Creates:
1. 💰 Finances Hub Page (under Home)
2. 💸 Transactions Tracker DB
3. 💳 Accounts & Balances DB
4. 🔄 Subscriptions & Fixed Costs DB
5. 🌐 Remittances & Wire Transfers DB

Seeds initial records from user budget, accounts, and subscriptions.
"""

import os
import sys
from dotenv import load_dotenv

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

load_dotenv()

from notion_client import Client

HOME_PAGE_ID = "e426cf6dd4524af4af933bfa1ad9994f"

def main():
    token = os.getenv("NOTION_TOKEN")
    if not token:
        print("❌ Error: NOTION_TOKEN is not set.")
        return

    client = Client(auth=token)

    print("==================================================")
    print(" 🚀 PROVISIONING NOTION FINANCES OPERATING SYSTEM")
    print("==================================================")

    # 1. Create or Find Finances Hub Parent Page
    print("\n1️⃣ Creating '💰 Finances Hub' under Home Dashboard...")
    try:
        hub_page = client.pages.create(
            parent={"page_id": HOME_PAGE_ID},
            icon={"type": "emoji", "emoji": "💰"},
            properties={
                "title": {
                    "title": [
                        {"type": "text", "text": {"content": "Finances Hub"}}
                    ]
                }
            },
            children=[
                {
                    "object": "block",
                    "type": "callout",
                    "callout": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": "💰 Central Finances Operating System — Managing US relocation, day-to-day expenditures, multi-currency USD/INR balances, subscriptions, and remittances."
                                }
                            }
                        ],
                        "icon": {"type": "emoji", "emoji": "💡"}
                    }
                },
                {
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [
                            {"type": "text", "text": {"content": "⚡ Quick Navigation & Databases"}}
                        ]
                    }
                }
            ]
        )
        hub_page_id = hub_page["id"]
        print(f"✅ Created Finances Hub Page: {hub_page_id} ({hub_page['url']})")
    except Exception as e:
        print(f"❌ Failed to create Finances Hub Page: {e}")
        return

    # 2. Create Accounts & Balances Database
    print("\n2️⃣ Creating '💳 Accounts & Balances' Database...")
    try:
        accounts_db = client.databases.create(
            parent={"page_id": hub_page_id},
            icon={"type": "emoji", "emoji": "💳"},
            title=[{"type": "text", "text": {"content": "Accounts & Balances"}}],
            properties={
                "Account Name": {"title": {}},
                "Type": {
                    "select": {
                        "options": [
                            {"name": "Checking", "color": "blue"},
                            {"name": "Credit Card", "color": "purple"},
                            {"name": "Forex Card", "color": "green"},
                            {"name": "Savings", "color": "yellow"},
                            {"name": "Cash", "color": "orange"},
                            {"name": "Split Ledger", "color": "pink"},
                        ]
                    }
                },
                "Currency": {
                    "select": {
                        "options": [
                            {"name": "USD", "color": "green"},
                            {"name": "INR", "color": "orange"},
                        ]
                    }
                },
                "Current Balance": {
                    "number": {"format": "number"}
                },
                "Credit Limit": {
                    "number": {"format": "number"}
                },
                "Payment Due Date": {"rich_text": {}},
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Active", "color": "green"},
                            {"name": "Archived", "color": "gray"},
                        ]
                    }
                },
                "Notes": {"rich_text": {}},
            }
        )
        accounts_db_id = accounts_db["id"]
        print(f"✅ Created Accounts DB: {accounts_db_id}")
    except Exception as e:
        print(f"❌ Failed to create Accounts DB: {e}")
        accounts_db_id = ""

    # 3. Create Transactions Tracker Database
    print("\n3️⃣ Creating '💸 Transactions Tracker' Database...")
    try:
        transactions_db = client.databases.create(
            parent={"page_id": hub_page_id},
            icon={"type": "emoji", "emoji": "💸"},
            title=[{"type": "text", "text": {"content": "Transactions Tracker"}}],
            properties={
                "Item / Merchant": {"title": {}},
                "Amount USD": {
                    "number": {"format": "dollar"}
                },
                "Amount INR": {
                    "number": {"format": "number"}
                },
                "Category": {
                    "select": {
                        "options": [
                            {"name": "🏠 Housing & Rent", "color": "blue"},
                            {"name": "🥗 Groceries & Essentials", "color": "green"},
                            {"name": "☕ Food & Dining", "color": "orange"},
                            {"name": "🎓 Tuition & Uni Fees", "color": "red"},
                            {"name": "💻 Tech & Electronics", "color": "purple"},
                            {"name": "🚗 Transport & Transit", "color": "yellow"},
                            {"name": "📚 Books & Supplies", "color": "brown"},
                            {"name": "💊 Health & Insurance", "color": "pink"},
                            {"name": "🔄 Subscriptions & Utilities", "color": "gray"},
                            {"name": "✈️ Travel & Relocation", "color": "blue"},
                            {"name": "💵 Income & Stipend", "color": "green"},
                            {"name": "🔄 Transfer & Wire", "color": "default"},
                            {"name": "📦 Miscellaneous", "color": "default"},
                        ]
                    }
                },
                "Date": {"date": {}},
                "Account": {
                    "select": {
                        "options": [
                            {"name": "Chase Total Checking", "color": "blue"},
                            {"name": "Discover it Credit Card", "color": "orange"},
                            {"name": "ICICI Forex Card", "color": "green"},
                            {"name": "Cash USD", "color": "yellow"},
                            {"name": "HDFC Savings INR", "color": "purple"},
                            {"name": "Other", "color": "gray"},
                        ]
                    }
                },
                "Transaction Type": {
                    "select": {
                        "options": [
                            {"name": "Expense", "color": "red"},
                            {"name": "Income", "color": "green"},
                            {"name": "Transfer", "color": "blue"},
                            {"name": "Split / Reimbursement", "color": "purple"},
                        ]
                    }
                },
                "Split Details": {"rich_text": {}},
                "Payment Status": {
                    "select": {
                        "options": [
                            {"name": "Paid", "color": "green"},
                            {"name": "Pending", "color": "yellow"},
                            {"name": "Reimbursed", "color": "blue"},
                        ]
                    }
                },
                "Receipt": {"files": {}},
                "Notes": {"rich_text": {}},
            }
        )
        transactions_db_id = transactions_db["id"]
        print(f"✅ Created Transactions DB: {transactions_db_id}")
    except Exception as e:
        print(f"❌ Failed to create Transactions DB: {e}")
        transactions_db_id = ""

    # 4. Create Subscriptions & Fixed Costs Database
    print("\n4️⃣ Creating '🔄 Subscriptions & Fixed Costs' Database...")
    try:
        subscriptions_db = client.databases.create(
            parent={"page_id": hub_page_id},
            icon={"type": "emoji", "emoji": "🔄"},
            title=[{"type": "text", "text": {"content": "Subscriptions & Fixed Costs"}}],
            properties={
                "Service Name": {"title": {}},
                "Cost USD": {
                    "number": {"format": "dollar"}
                },
                "Billing Frequency": {
                    "select": {
                        "options": [
                            {"name": "Monthly", "color": "blue"},
                            {"name": "Quarterly", "color": "purple"},
                            {"name": "Per Semester", "color": "red"},
                            {"name": "Annual", "color": "green"},
                            {"name": "One-time", "color": "gray"},
                        ]
                    }
                },
                "Billing Day": {"number": {"format": "number"}},
                "Payment Method": {
                    "select": {
                        "options": [
                            {"name": "Chase Total Checking", "color": "blue"},
                            {"name": "Discover it Credit Card", "color": "orange"},
                            {"name": "ICICI Forex Card", "color": "green"},
                            {"name": "Other", "color": "gray"},
                        ]
                    }
                },
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Active", "color": "green"},
                            {"name": "Paused", "color": "yellow"},
                            {"name": "To Cancel / Trial", "color": "red"},
                            {"name": "Completed", "color": "gray"},
                        ]
                    }
                },
                "Notes": {"rich_text": {}},
            }
        )
        subscriptions_db_id = subscriptions_db["id"]
        print(f"✅ Created Subscriptions DB: {subscriptions_db_id}")
    except Exception as e:
        print(f"❌ Failed to create Subscriptions DB: {e}")
        subscriptions_db_id = ""

    # 5. Create Remittances & Wire Transfers Database
    print("\n5️⃣ Creating '🌐 Remittances & Wire Transfers' Database...")
    try:
        remittances_db = client.databases.create(
            parent={"page_id": hub_page_id},
            icon={"type": "emoji", "emoji": "🌐"},
            title=[{"type": "text", "text": {"content": "Remittances & Wire Transfers"}}],
            properties={
                "Transfer Title": {"title": {}},
                "Source Account": {
                    "select": {
                        "options": [
                            {"name": "ICICI Bank India", "color": "orange"},
                            {"name": "HDFC Bank India", "color": "blue"},
                            {"name": "SBI Bank India", "color": "green"},
                            {"name": "Other", "color": "gray"},
                        ]
                    }
                },
                "Destination Account": {
                    "select": {
                        "options": [
                            {"name": "Chase Total Checking", "color": "blue"},
                            {"name": "ICICI Forex Card", "color": "green"},
                            {"name": "Other", "color": "gray"},
                        ]
                    }
                },
                "Sent INR": {"number": {"format": "number"}},
                "Received USD": {"number": {"format": "dollar"}},
                "Effective FX Rate": {"number": {"format": "number"}},
                "Wire Fees & TCS": {"number": {"format": "number"}},
                "Date Initiated": {"date": {}},
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Initiated", "color": "yellow"},
                            {"name": "In Transit", "color": "blue"},
                            {"name": "Credited", "color": "green"},
                        ]
                    }
                },
            }
        )
        remittances_db_id = remittances_db["id"]
        print(f"✅ Created Remittances DB: {remittances_db_id}")
    except Exception as e:
        print(f"❌ Failed to create Remittances DB: {e}")
        remittances_db_id = ""

    # 6. Seed Accounts
    if accounts_db_id:
        print("\n🌱 Seeding initial Accounts & Balances...")
        seed_accounts = [
            {"name": "Chase Total Checking", "type": "Checking", "cur": "USD", "bal": 0.0, "notes": "Primary US checking account"},
            {"name": "Discover it Credit Card", "type": "Credit Card", "cur": "USD", "bal": 0.0, "limit": 1500.0, "due": "20th of month", "notes": "5% rotating cashback student card"},
            {"name": "ICICI Forex Card", "type": "Forex Card", "cur": "USD", "bal": 2000.0, "notes": "Pre-loaded travel card for transit & initial spend"},
            {"name": "Cash USD", "type": "Cash", "cur": "USD", "bal": 500.0, "notes": "Physical USD bills for immediate transit"},
            {"name": "HDFC Savings INR", "type": "Savings", "cur": "INR", "bal": 150000.0, "notes": "Primary Indian bank account"},
            {"name": "Roommates Split Ledger (Rehan & Alex)", "type": "Split Ledger", "cur": "USD", "bal": 0.0, "notes": "Tracks pending roommate IOUs & splits"},
        ]
        for acc in seed_accounts:
            try:
                props = {
                    "Account Name": {"title": [{"text": {"content": acc["name"]}}]},
                    "Type": {"select": {"name": acc["type"]}},
                    "Currency": {"select": {"name": acc["cur"]}},
                    "Current Balance": {"number": acc["bal"]},
                    "Status": {"select": {"name": "Active"}},
                }
                if "limit" in acc:
                    props["Credit Limit"] = {"number": acc["limit"]}
                if "due" in acc:
                    props["Payment Due Date"] = {"rich_text": [{"text": {"content": acc["due"]}}]}
                if "notes" in acc:
                    props["Notes"] = {"rich_text": [{"text": {"content": acc["notes"]}}]}
                client.pages.create(parent={"database_id": accounts_db_id}, properties=props)
                print(f"  + Added Account: {acc['name']}")
            except Exception as e:
                print(f"  ! Error seeding account {acc['name']}: {e}")

    # 7. Seed Subscriptions & Fixed Costs
    if subscriptions_db_id:
        print("\n🌱 Seeding Subscriptions & Recurring Bills...")
        seed_subs = [
            {"name": "Mint Mobile (Phone Plan)", "cost": 15.0, "freq": "Monthly", "day": 1, "pm": "Chase Total Checking", "status": "Active", "notes": "$15/mo introductory 3-month upfront plan ($45)"},
            {"name": "Housing Rent (Amherst Apt)", "cost": 700.0, "freq": "Monthly", "day": 1, "pm": "Chase Total Checking", "status": "Active", "notes": "Sept $1000 with $300 roommate recovery; Oct waived; Nov $300 via referral credit; Dec-Jan $700"},
            {"name": "Apartment Utilities & Wifi (Split)", "cost": 30.0, "freq": "Monthly", "day": 15, "pm": "Chase Total Checking", "status": "Active", "notes": "Eversource electric & internet split estimate"},
            {"name": "ChatGPT Plus / AI Tools", "cost": 20.0, "freq": "Monthly", "day": 10, "pm": "Discover it Credit Card", "status": "Active", "notes": "LLM & Research coding tool subscription"},
            {"name": "iCloud+ Storage", "cost": 2.99, "freq": "Monthly", "day": 5, "pm": "Discover it Credit Card", "status": "Active", "notes": "200GB iCloud backup plan"},
            {"name": "UMass Health Insurance", "cost": 4443.0, "freq": "Annual", "day": 1, "pm": "Chase Total Checking", "status": "Active", "notes": "Mandatory student health benefit plan for Sem 1 + 2"},
            {"name": "Fall '26 Tuition & Uni Fees", "cost": 22262.5, "freq": "Per Semester", "day": 1, "pm": "Chase Total Checking", "status": "Active", "notes": "Bursar tuition bill (Health insurance factored in total)"},
        ]
        for sub in seed_subs:
            try:
                props = {
                    "Service Name": {"title": [{"text": {"content": sub["name"]}}]},
                    "Cost USD": {"number": sub["cost"]},
                    "Billing Frequency": {"select": {"name": sub["freq"]}},
                    "Billing Day": {"number": sub["day"]},
                    "Payment Method": {"select": {"name": sub["pm"]}},
                    "Status": {"select": {"name": sub["status"]}},
                    "Notes": {"rich_text": [{"text": {"content": sub["notes"]}}]},
                }
                client.pages.create(parent={"database_id": subscriptions_db_id}, properties=props)
                print(f"  + Added Subscription/Bill: {sub['name']}")
            except Exception as e:
                print(f"  ! Error seeding subscription {sub['name']}: {e}")

    # 8. Seed Initial Transactions
    if transactions_db_id:
        print("\n🌱 Seeding initial relocation transactions from user budget...")
        seed_tx = [
            {"item": "Housing Security Deposit (Paid by Girish Kaka)", "usd": 1000.0, "inr": 97000.0, "cat": "🏠 Housing & Rent", "acc": "Other", "type": "Expense", "status": "Paid", "notes": "Security deposit for Amherst housing"},
            {"item": "Travel to US (Air Ticket)", "usd": 870.0, "inr": 84390.0, "cat": "✈️ Travel & Relocation", "acc": "HDFC Savings INR", "type": "Expense", "status": "Paid", "notes": "Flight ticket to US"},
            {"item": "Pre-departure Supplies & Medicines", "usd": 100.0, "inr": 9600.0, "cat": "🥗 Groceries & Essentials", "acc": "HDFC Savings INR", "type": "Expense", "status": "Paid", "notes": "Bought in India before departure"},
        ]
        for tx in seed_tx:
            try:
                props = {
                    "Item / Merchant": {"title": [{"text": {"content": tx["item"]}}]},
                    "Amount USD": {"number": tx["usd"]},
                    "Amount INR": {"number": tx["inr"]},
                    "Category": {"select": {"name": tx["cat"]}},
                    "Account": {"select": {"name": tx["acc"]}},
                    "Transaction Type": {"select": {"name": tx["type"]}},
                    "Payment Status": {"select": {"name": tx["status"]}},
                    "Date": {"date": {"start": "2026-08-25"}},
                    "Notes": {"rich_text": [{"text": {"content": tx["notes"]}}]},
                }
                client.pages.create(parent={"database_id": transactions_db_id}, properties=props)
                print(f"  + Added Transaction: {tx['item']}")
            except Exception as e:
                print(f"  ! Error seeding transaction {tx['item']}: {e}")

    print("\n==================================================")
    print(" 🎉 PROVISIONING COMPLETE!")
    print("==================================================")
    print(f"NOTION_FINANCES_HUB_ID={hub_page_id}")
    print(f"NOTION_TRANSACTIONS_DB_ID={transactions_db_id}")
    print(f"NOTION_ACCOUNTS_DB_ID={accounts_db_id}")
    print(f"NOTION_SUBSCRIPTIONS_DB_ID={subscriptions_db_id}")
    print(f"NOTION_REMITTANCES_DB_ID={remittances_db_id}")
    print("==================================================")

if __name__ == "__main__":
    main()
