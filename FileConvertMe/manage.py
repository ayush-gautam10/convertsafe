#!/usr/bin/env python3
"""
ConvertSafe Management Tool
Manage service, API keys, users, and payments
"""

import sqlite3
import secrets
import argparse
from datetime import datetime, timedelta
from tabulate import tabulate
import os

DB_PATH = 'convertsafe.db'

def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT UNIQUE NOT NULL,
                  email TEXT,
                  tier TEXT DEFAULT 'free',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  paid_until TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS conversions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT,
                  from_format TEXT,
                  to_format TEXT,
                  file_size INTEGER,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(api_key) REFERENCES users(api_key))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS payments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT,
                  amount REAL,
                  tier TEXT,
                  payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  valid_until TIMESTAMP,
                  FOREIGN KEY(api_key) REFERENCES users(api_key))''')
    
    conn.commit()
    conn.close()

def create_user(email, tier='free'):
    """Create new user with API key"""
    api_key = f"cs_{secrets.token_urlsafe(32)}"
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    try:
        c.execute('''INSERT INTO users (api_key, email, tier)
                     VALUES (?, ?, ?)''', (api_key, email, tier))
        conn.commit()
        print(f"✓ User created!")
        print(f"  Email: {email}")
        print(f"  API Key: {api_key}")
        print(f"  Tier: {tier}")
        print(f"\nUse this API key in requests:")
        print(f"  curl -H 'X-API-Key: {api_key}' http://localhost:5000/api/health")
        return api_key
    except sqlite3.IntegrityError:
        print("✗ Error: User already exists!")
        return None
    finally:
        conn.close()

def upgrade_user(api_key, tier, months=1):
    """Upgrade user tier"""
    paid_until = datetime.now() + timedelta(days=30*months)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''UPDATE users SET tier = ?, paid_until = ?
                 WHERE api_key = ?''', (tier, paid_until, api_key))
    conn.commit()
    conn.close()
    
    print(f"✓ User upgraded to {tier} until {paid_until.strftime('%Y-%m-%d')}")

def list_users():
    """List all users"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    c.execute('''SELECT email, tier, created_at, paid_until 
                 FROM users ORDER BY created_at DESC''')
    
    rows = c.fetchall()
    if rows:
        data = [[r['email'], r['tier'], r['created_at'], r['paid_until'] or 'N/A'] for r in rows]
        print(tabulate(data, headers=['Email', 'Tier', 'Created', 'Paid Until']))
    else:
        print("No users yet")
    
    conn.close()

def get_stats():
    """Get service statistics"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Total conversions
    c.execute("SELECT COUNT(*) FROM conversions")
    total_conversions = c.fetchone()[0]
    
    # Total users
    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]
    
    # Paid users
    c.execute("SELECT COUNT(*) FROM users WHERE tier != 'free'")
    paid_users = c.fetchone()[0]
    
    # Total data processed
    c.execute("SELECT SUM(file_size) FROM conversions")
    total_size = c.fetchone()[0] or 0
    
    # Revenue estimate
    c.execute('''SELECT tier, COUNT(*) FROM users WHERE tier != 'free' GROUP BY tier''')
    tier_counts = c.fetchall()
    
    print("\n" + "="*50)
    print("ConvertSafe Service Statistics")
    print("="*50)
    print(f"Total Users: {total_users}")
    print(f"Paid Users: {paid_users}")
    print(f"Total Conversions: {total_conversions}")
    print(f"Data Processed: {total_size / 1024 / 1024 / 1024:.2f} GB")
    print("\nPaid Breakdown:")
    for tier, count in tier_counts:
        if tier == 'pro':
            revenue = count * 199
        else:  # premium
            revenue = count * 999
        print(f"  {tier.capitalize()}: {count} users (₹{revenue}/month estimated)")
    print("="*50 + "\n")
    
    conn.close()

def reset_password(api_key):
    """Generate new API key for user"""
    new_key = f"cs_{secrets.token_urlsafe(32)}"
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''UPDATE users SET api_key = ? WHERE api_key = ?''', 
              (new_key, api_key))
    conn.commit()
    conn.close()
    
    print(f"✓ New API key generated: {new_key}")
    return new_key

def delete_user(api_key):
    """Delete user account"""
    confirm = input(f"Delete user {api_key}? (yes/no): ")
    if confirm.lower() != 'yes':
        print("Cancelled")
        return
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("DELETE FROM users WHERE api_key = ?", (api_key,))
    c.execute("DELETE FROM conversions WHERE api_key = ?", (api_key,))
    c.execute("DELETE FROM payments WHERE api_key = ?", (api_key,))
    
    conn.commit()
    conn.close()
    
    print(f"✓ User deleted")

def main():
    init_db()
    
    parser = argparse.ArgumentParser(description='ConvertSafe Management Tool')
    subparsers = parser.add_subparsers(dest='command')
    
    # Create user
    create_parser = subparsers.add_parser('create', help='Create new user')
    create_parser.add_argument('email', help='User email')
    create_parser.add_argument('--tier', default='free', help='User tier (free/pro/premium)')
    
    # Upgrade user
    upgrade_parser = subparsers.add_parser('upgrade', help='Upgrade user tier')
    upgrade_parser.add_argument('api_key', help='User API key')
    upgrade_parser.add_argument('tier', help='New tier (pro/premium)')
    upgrade_parser.add_argument('--months', type=int, default=1, help='Subscription length')
    
    # List users
    subparsers.add_parser('list', help='List all users')
    
    # Statistics
    subparsers.add_parser('stats', help='Show service statistics')
    
    # Reset API key
    reset_parser = subparsers.add_parser('reset-key', help='Generate new API key')
    reset_parser.add_argument('api_key', help='Current API key')
    
    # Delete user
    delete_parser = subparsers.add_parser('delete', help='Delete user')
    delete_parser.add_argument('api_key', help='User API key')
    
    args = parser.parse_args()
    
    if args.command == 'create':
        create_user(args.email, args.tier)
    elif args.command == 'upgrade':
        upgrade_user(args.api_key, args.tier, args.months)
    elif args.command == 'list':
        list_users()
    elif args.command == 'stats':
        get_stats()
    elif args.command == 'reset-key':
        reset_password(args.api_key)
    elif args.command == 'delete':
        delete_user(args.api_key)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
