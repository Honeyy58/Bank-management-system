import streamlit as st
import json
import os
import hashlib
import random
import string
from datetime import datetime
import pandas as pd

# ─────────────────────────────────────────────
#  CONFIG & APP STYLE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Apex Bank Management System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to elevate UI aesthetics
st.markdown("""
    <style>
    .main-header { font-size: 2.2rem; color: #1E3A8A; font-weight: bold; margin-bottom: 1rem; }
    .sub-header { font-size: 1.2rem; color: #4B5563; margin-bottom: 2rem; }
    .metric-card { background-color: #F3F4F6; padding: 1.5rem; border-radius: 0.5rem; border-left: 5px solid #3B82F6; }
    .stButton>button { width: 100%; }
    </style>
""", unsafe_allow_html=True)

DATA_FILE = "bank_data.json"

# ─────────────────────────────────────────────
#  CORE UTILITIES & UTILS
# ─────────────────────────────────────────────
def hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode()).hexdigest()

def generate_account_number() -> str:
    return "ACC" + "".join(random.choices(string.digits, k=10))

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except:
            return {"accounts": {}}
    return {"accounts": {}}

def save_data(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_transaction(account: dict, ttype: str, amount: float, description: str, balance_after: float):
    account.setdefault("transactions", []).append({
        "id": "TXN" + "".join(random.choices(string.digits, k=8)),
        "type": ttype,
        "amount": amount,
        "description": description,
        "balance_after": balance_after,
        "timestamp": now_str()
    })

# Initialize data session state
if 'bank_data' not in st.session_state:
    st.session_state.bank_data = load_data()

if 'admin_authenticated' not in st.session_state:
    st.session_state.admin_authenticated = False

# Helper to verify auth inside Streamlit UI elements safely
def check_auth(acc_no, pin_input):
    accounts = st.session_state.bank_data["accounts"]
    if acc_no not in accounts:
        return False, "Account number not found."
    acc = accounts[acc_no]
    if acc["status"] != "Active":
        return False, f"Account status is currently '{acc['status']}'. Action denied."
    if hash_pin(pin_input) != acc["pin"]:
        return False, "Incorrect PIN validation code."
    return True, acc

# ─────────────────────────────────────────────
#  SIDEBAR NAVIGATION & ROLE MANAGEMENT
# ─────────────────────────────────────────────
st.sidebar.markdown("# 🏦 Apex Digital Bank")
st.sidebar.markdown("---")

# Role Selection Menu
app_role = st.sidebar.selectbox("Choose System Portal Role", ["👤 User View", "👑 Admin View"])

# Filter navigation menus dynamically based on current role perspective
if app_role == "👤 User View":
    menu_choice = st.sidebar.radio(
        "Select Action / Feature",
        [
            "Dashboard Overview",
            "Create New Account",
            "Deposit Money",
            "Withdraw Money",
            "Transfer Funds",
            "Check Balance",
            "Transaction History",
            "Account Statement (Filters)",
            "Track Transaction by ID",
            "Mini Statement",
            "Change Security PIN",
            "Update Profile Details",
            "Freeze / Unfreeze Account",
            "Close / Terminate Account"
        ]
    )
else:
    menu_choice = "Admin — Master Accounts View"

st.sidebar.markdown("---")
st.sidebar.info("💡 Keep your 4-Digit Security PIN confidential at all times.")

# ─────────────────────────────────────────────
#  APP LOGIC ROUTING
# ─────────────────────────────────────────────
data = st.session_state.bank_data

if menu_choice == "Dashboard Overview":
    st.markdown("<div class='main-header'>Welcome to Apex Digital Banking Portal</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Select an operation from the sidebar dashboard to manage core assets safely.</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.info("### ⚡ Fast Transactions\nEasily deposit, withdraw, or transfer funds peer-to-peer securely.")
    with col2:
        st.success("### 📊 Live Statements\nTrack history up to the second, filter out transactions, and track individual items by serial ID.")

elif menu_choice == "Create New Account":
    st.markdown("<div class='main-header'>Create New Bank Account</div>", unsafe_allow_html=True)
    
    with st.form("create_acc_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")
        acc_type = st.selectbox("Account Type", ["Savings", "Current", "Fixed Deposit", "Salary"])
        
        col1, col2 = st.columns(2)
        with col1:
            pin = st.text_input("Set 4-Digit PIN", type="password", max_chars=4)
        with col2:
            pin2 = st.text_input("Confirm 4-Digit PIN", type="password", max_chars=4)
            
        initial = st.number_input("Initial Deposit Amount (₹)", min_value=0.0, step=500.0)
        submit = st.form_submit_button("Generate Account Asset")
        
        if submit:
            if not name:
                st.error("Name field cannot be blank.")
            elif len(pin) != 4 or not pin.isdigit() or pin != pin2:
                st.error("PIN errors: Verify digits match and consist exactly of 4 numbers.")
            else:
                acc_no = generate_account_number()
                account = {
                    "account_number": acc_no,
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "type": acc_type,
                    "pin": hash_pin(pin),
                    "balance": initial,
                    "status": "Active",
                    "created_at": now_str(),
                    "transactions": []
                }
                if initial > 0:
                    add_transaction(account, "CREDIT", initial, "Account opening deposit", initial)
                
                data["accounts"][acc_no] = account
                save_data(data)
                
                st.balloons()
                st.success(f"🎉 Account registration success for {name}!")
                st.code(f"Account Number : {acc_no}\nAccount Type   : {acc_type}\nOpening Balance: ₹{initial:,.2f}", language="text")

elif menu_choice == "Deposit Money":
    st.markdown("<div class='main-header'>Deposit Money</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Enter Account PIN", type="password")
    amount = st.number_input("Deposit Amount (₹)", min_value=0.01, step=100.0)
    desc = st.text_input("Description (Optional)", placeholder="Cash Deposit")
    
    if st.button("Execute Deposit"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            acc = res
            final_desc = desc if desc.strip() else "Cash Deposit"
            acc["balance"] += amount
            add_transaction(acc, "CREDIT", amount, final_desc, acc["balance"])
            save_data(data)
            st.success(f"Successfully credited ₹{amount:,.2f} into account {acc_no}.")
            st.metric("Updated Available Balance", f"₹{acc['balance']:,.2f}")

elif menu_choice == "Withdraw Money":
    st.markdown("<div class='main-header'>Withdraw Money</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Enter Account PIN", type="password")
    amount = st.number_input("Withdrawal Amount (₹)", min_value=0.01, step=100.0)
    desc = st.text_input("Description (Optional)", placeholder="Cash Withdrawal")
    
    if st.button("Process Withdrawal"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            acc = res
            if amount > acc["balance"]:
                st.error(f"Insufficient funds available. Available Balance: ₹{acc['balance']:,.2f}")
            else:
                final_desc = desc if desc.strip() else "Cash Withdrawal"
                acc["balance"] -= amount
                add_transaction(acc, "DEBIT", amount, final_desc, acc["balance"])
                save_data(data)
                st.success(f"Successfully debited ₹{amount:,.2f} from account {acc_no}.")
                st.metric("Updated Balance Remaining", f"₹{acc['balance']:,.2f}")

elif menu_choice == "Transfer Funds":
    st.markdown("<div class='main-header'>Peer to Peer Fund Transfer</div>", unsafe_allow_html=True)
    
    from_no = st.text_input("Source Account Number")
    pin_input = st.text_input("Source Account PIN", type="password")
    to_no = st.text_input("Recipient Account Number")
    amount = st.number_input("Transfer Amount (₹)", min_value=0.01, step=500.0)
    note = st.text_input("Remarks / Notes", placeholder="Fund Transfer")
    
    if st.button("Complete Transaction Pipeline"):
        is_ok, res = check_auth(from_no, pin_input)
        if not is_ok:
            st.error(res)
        elif to_no not in data["accounts"]:
            st.error("Recipient target ledger missing or structural profile unfound.")
        elif from_no == to_no:
            st.error("Transactions must loop to external nodes. (Cannot wire money directly back into sender context).")
        elif data["accounts"][to_no]["status"] != "Active":
            st.error("Recipient balance node state is set inactive or locked.")
        else:
            from_acc = res
            to_acc = data["accounts"][to_no]
            
            if amount > from_acc["balance"]:
                st.error(f"Insufficient funding resources inside system asset. Balance: ₹{from_acc['balance']:,.2f}")
            else:
                ref = "REF" + "".join(random.choices(string.digits, k=8))
                final_note = note if note.strip() else "Fund Transfer"
                
                from_acc["balance"] -= amount
                add_transaction(from_acc, "DEBIT", amount, f"Transfer to {to_no} | {final_note} | Ref:{ref}", from_acc["balance"])
                
                to_acc["balance"] += amount
                add_transaction(to_acc, "CREDIT", amount, f"Transfer from {from_no} | {final_note} | Ref:{ref}", to_acc["balance"])
                
                save_data(data)
                st.success(f"Transferred ₹{amount:,.2f} over network to {to_acc['name']} securely.")
                st.info(f"System Settlement Reference Token: {ref}")

elif menu_choice == "Check Balance":
    st.markdown("<div class='main-header'>Check Balance Details</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    
    if st.button("Fetch Balance Realtime"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            acc = res
            st.markdown(f"### Holder Profile: **{acc['name']}**")
            st.text(f"Account Standard Node: {acc['type']} | Status: {acc['status']}")
            st.metric("Total Vault Balance Valued", f"₹{acc['balance']:,.2f}")

elif menu_choice == "Transaction History":
    st.markdown("<div class='main-header'>Full Transaction Ledger</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    limit = st.number_input("Limit Records Rendered (0 for Complete View)", min_value=0, value=10)
    
    if st.button("Query Ledger History"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            txns = res.get("transactions", [])
            if not txns:
                st.warning("No records logged inside current node parameters yet.")
            else:
                txns_to_show = txns[::-1] if limit == 0 else txns[-limit:][::-1]
                df = pd.DataFrame(txns_to_show)
                st.dataframe(df[["id", "timestamp", "type", "amount", "balance_after", "description"]], use_container_width=True)

elif menu_choice == "Account Statement (Filters)":
    st.markdown("<div class='main-header'>Advanced Account Statement Engine</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    filter_type = st.selectbox("Transaction Filter Modality", ["All Records", "Credits Only", "Debits Only", "Date Constraints Mode"])
    
    start_dt = st.date_input("Start Threshold Target Date", datetime.now())
    end_dt = st.date_input("End Target Date Constraints Window", datetime.now())
    
    if st.button("Generate Screen Filter Execution"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            txns = res.get("transactions", [])
            filtered = txns
            
            if filter_type == "Credits Only":
                filtered = [t for t in txns if t["type"] == "CREDIT"]
            elif filter_type == "Debits Only":
                filtered = [t for t in txns if t["type"] == "DEBIT"]
            elif filter_type == "Date Constraints Mode":
                try:
                    filtered = [
                        t for t in txns
                        if start_dt <= datetime.strptime(t["timestamp"][:10], "%Y-%m-%d").date() <= end_dt
                    ]
                except Exception as e:
                    st.error(f"Date formatting pipeline crash tracking error: {e}")
                    filtered = []
            
            if not filtered:
                st.info("No matching database traces match parameters selected.")
            else:
                df = pd.DataFrame(filtered)
                st.dataframe(df[["id", "timestamp", "type", "amount", "description"]], use_container_width=True)
                
                total_credit = sum(t["amount"] for t in filtered if t["type"] == "CREDIT")
                total_debit = sum(t["amount"] for t in filtered if t["type"] == "DEBIT")
                
                c1, c2, c3 = st.columns(3)
                c1.metric("Cumulative Credits Accumulated", f"₹{total_credit:,.2f}")
                c2.metric("Cumulative Debits Deducted", f"₹{total_debit:,.2f}")
                c3.metric("Net Flow Velocity", f"₹{total_credit - total_debit:,.2f}")

elif menu_choice == "Track Transaction by ID":
    st.markdown("<div class='main-header'>Track Transaction Document Entry</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    txn_id = st.text_input("Target Transaction ID Token (e.g. TXN12345678)")
    
    if st.button("Locate ID Record Reference"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            found = next((t for t in res.get("transactions", []) if t["id"] == txn_id.strip()), None)
            if not found:
                st.error(f"Transaction ID token reference string '{txn_id}' unfound inside log system data.")
            else:
                st.json(found)

elif menu_choice == "Mini Statement":
    st.markdown("<div class='main-header'>Mini Statement Trace Pipeline</div>", unsafe_allow_html=True)
    st.caption("Fetches the final 5 activities written into account database context.")
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    
    if st.button("Query Final Activity Profiles"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        else:
            txns = res.get("transactions", [])[-5:][::-1]
            if not txns:
                st.warning("No recent operations found.")
            else:
                for t in txns:
                    color = "green" if t["type"] == "CREDIT" else "red"
                    st.markdown(f"**{t['timestamp']}** | <span style='color:{color}'>{t['type']}</span> | **₹{t['amount']:,.2f}** | *{t['description']}*", unsafe_allow_html=True)

elif menu_choice == "Change Security PIN":
    st.markdown("<div class='main-header'>Update Profile Authentication Pin</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    old_pin = st.text_input("Verify Existing PIN", type="password")
    new_pin = st.text_input("Provide 4-Digit Security Entry", type="password", max_chars=4)
    new_pin_conf = st.text_input("Confirm Security Entry", type="password", max_chars=4)
    
    if st.button("Overwrite Key Credentials"):
        is_ok, res = check_auth(acc_no, old_pin)
        if not is_ok:
            st.error(res)
        elif len(new_pin) != 4 or not new_pin.isdigit() or new_pin != new_pin_conf:
            st.error("Mismatched security arrays or entry format errors detected.")
        else:
            res["pin"] = hash_pin(new_pin)
            save_data(data)
            st.success("Authorization configurations re-secured successfully.")

elif menu_choice == "Update Profile Details":
    st.markdown("<div class='main-header'>Update Information Node Profiles</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    
    is_ok, res = check_auth(acc_no, pin_input) if (acc_no and pin_input) else (False, None)
    
    with st.form("update_profile_form"):
        new_name = st.text_input("Full Name String Update", value=res["name"] if is_ok else "")
        new_email = st.text_input("Contact Email Config", value=res["email"] if is_ok else "")
        new_phone = st.text_input("Contact Cellular Route Phone", value=res["phone"] if is_ok else "")
        save_btn = st.form_submit_button("Commit Global Modifications")
        
        if save_btn:
            if not is_ok:
                st.error("Verify security authentication configurations beforehand.")
            else:
                if new_name.strip(): res["name"] = new_name
                if new_email.strip(): res["email"] = new_email
                if new_phone.strip(): res["phone"] = new_phone
                save_data(data)
                st.success("Metadata modification pipelines completed successfully.")

elif menu_choice == "Freeze / Unfreeze Account":
    st.markdown("<div class='main-header'>Freeze / Unfreeze Node Framework State</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    
    if st.button("Change Account Lifecycle State"):
        accounts = data["accounts"]
        if acc_no not in accounts:
            st.error("Target node path empty.")
        elif hash_pin(pin_input) != accounts[acc_no]["pin"]:
            st.error("Validation failed.")
        else:
            acc = accounts[acc_no]
            if acc["status"] == "Active":
                acc["status"] = "Frozen"
                st.warning("Account state transitioned into FROZEN mode.")
            elif acc["status"] == "Frozen":
                acc["status"] = "Active"
                st.success("Account network configuration returned to active routing status.")
            else:
                st.error(f"Cannot shift state from custom system mode: '{acc['status']}'.")
            save_data(data)

elif menu_choice == "Close / Terminate Account":
    st.markdown("<div class='main-header'>Terminate Ledger Context</div>", unsafe_allow_html=True)
    
    acc_no = st.text_input("Account Number")
    pin_input = st.text_input("Account PIN", type="password")
    confirm_text = st.text_input("Verify execution payload actions by typing exactly 'CLOSE'", autocomplete="off")
    
    if st.button("Execute Hard System Deletion"):
        is_ok, res = check_auth(acc_no, pin_input)
        if not is_ok:
            st.error(res)
        elif res["balance"] > 0:
            st.error(f"Liquid ledger balances exist: (₹{res['balance']:,.2f}). Clear funds out of ledger before terminating account pipeline.")
        elif confirm_text != "CLOSE":
            st.error("Authorization input validation string unmatched.")
        else:
            res["status"] = "Closed"
            save_data(data)
            st.success(f"Ledger configuration reference item {acc_no} updated to CLOSED profile status.")

elif menu_choice == "Admin — Master Accounts View":
    st.markdown("<div class='main-header'>👑 Core Admin Operations Control Center</div>", unsafe_allow_html=True)
    
    if not st.session_state.admin_authenticated:
        st.markdown("### Secure Administrator Authentication")
        with st.form("admin_login_form"):
            admin_pwd = st.text_input("Admin System Management Override Password", type="password")
            login_submitted = st.form_submit_button("Authenticate Access Path")
            
            if login_submitted:
                if hash_pin(admin_pwd) == hash_pin("admin123"):
                    st.session_state.admin_authenticated = True
                    st.rerun()
                else:
                    st.error("Admin identity validation mismatch verification.")
    else:
        # Logout option
        if st.button("🔒 Terminate Session Access"):
            st.session_state.admin_authenticated = False
            st.rerun()
            
        accounts = data.get("accounts", {})
        if not accounts:
            st.warning("No storage ledger items allocated in database yet.")
        else:
            # Bank-wide aggregations
            total_balance = sum(a["balance"] for a in accounts.values())
            active = sum(1 for a in accounts.values() if a["status"] == "Active")
            frozen = sum(1 for a in accounts.values() if a["status"] == "Frozen")
            closed = sum(1 for a in accounts.values() if a["status"] == "Closed")
            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Active Node Objects", active)
            c2.metric("Frozen Accounts Locked", frozen)
            c3.metric("Closed Archives Records", closed)
            c4.metric("Aggregated Network Deposits", f"₹{total_balance:,.2f}")
            
            st.markdown("---")
            
            # Sub-navigation inside Admin dashboard view
            admin_tab1, admin_tab2 = st.tabs(["📋 Complete Users Registry", "🔍 Deep Audit Individual User"])
            
            with admin_tab1:
                st.markdown("### Master Registration Directory View")
                df_admin = pd.DataFrame(list(accounts.values()))
                st.dataframe(df_admin[["account_number", "name", "email", "phone", "type", "status", "balance", "created_at"]], use_container_width=True)
                
            with admin_tab2:
                st.markdown("### Inspect Target Account Balances & Transfer Logs")
                account_map = {acc_id: f"{acc_id} ({info['name']})" for acc_id, info in accounts.items()}
                target_user_acc = st.selectbox("Select User Profile to Audit", options=list(account_map.keys()), format_func=lambda x: account_map[x])
                
                if target_user_acc:
                    user_data = accounts[target_user_acc]
                    
                    # Layout Summary data cleanly
                    v1, v2, v3 = st.columns(3)
                    v1.metric("Current Balance Status", f"₹{user_data['balance']:,.2f}")
                    v2.write(f"**Account Type:** {user_data['type']}")
                    v2.write(f"**Account Status Link:** `{user_data['status']}`")
                    v3.write(f"**Email Contact:** {user_data['email']}")
                    v3.write(f"**Phone Node:** {user_data['phone']}")
                    
                    st.markdown("#### Operational Log Ledger History Trails")
                    user_txns = user_data.get("transactions", [])
                    if not user_txns:
                        st.info("No recorded ledger transactions exist for this node block path.")
                    else:
                        df_user_txns = pd.DataFrame(user_txns)[::-1]
                        st.dataframe(df_user_txns[["id", "timestamp", "type", "amount", "balance_after", "description"]], use_container_width=True)