import streamlit as st
import pandas as pd
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="irfan123",
        database="sales_management"
    )

def login_page():
    st.title("Sales Intelligence Hub")
    st.subheader("System Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Login"):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user != None:
            st.session_state['logged_in'] = True
            st.session_state['username'] = user['username']
            st.session_state['role'] = user['role']
            st.session_state['branch_id'] = user['branch_id']
            st.success("Login Successful!")
            st.rerun() 
        else:
            st.error("Invalid Username or Password")

def dashboard():
    st.sidebar.title(f"Welcome, {st.session_state['username']}! ")
    st.sidebar.write(f"**Role:** {st.session_state['role']}")
    
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    st.sidebar.markdown("---")
    
    menu_options = ["View Sales", "Add New Sale", "Add Payment Split", "Insights & Reporting"]
    choice = st.sidebar.radio("Navigation Menu", menu_options)

    if choice == "View Sales":
        st.header("Customer Sales Data")
        
        conn = get_db_connection()
        
        if st.session_state['role'] == 'Super Admin':
            query = "SELECT * FROM customer_sales"
        else:
            branch_id = st.session_state['branch_id']
            query = f"SELECT * FROM customer_sales WHERE branch_id = {branch_id}"
            
        df = pd.read_sql(query, conn)
        conn.close()
        
        df['date'] = pd.to_datetime(df['date']).dt.date
            
        st.subheader("Filter Records")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            branch_list = ["All"] + list(df['branch_id'].unique())
            branch_filter = st.selectbox("Branch ID", branch_list)
            
        with col2:
            product_list = ["All"] + list(df['product_name'].unique())
            product_filter = st.selectbox("Product", product_list)
            
        with col3:         
            if df.empty == True:
                min_date = pd.to_datetime("2024-01-01").date()
            else:
                min_date = df['date'].min()
            start_date = st.date_input("Start Date", min_date)
            
        with col4:
            if df.empty == True:
                max_date = pd.to_datetime("2024-12-31").date()
            else:
                max_date = df['date'].max()
            end_date = st.date_input("End Date", max_date)

        filtered_df = df.copy()
        
        if branch_filter != "All":
            filtered_df = filtered_df[filtered_df['branch_id'] == branch_filter]
            
        if product_filter != "All":
            filtered_df = filtered_df[filtered_df['product_name'] == product_filter]  
                     
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]
        
        st.dataframe(filtered_df, use_container_width=True)

    elif choice == "Add New Sale":
        st.header("Add New Customer Sale")
        
        with st.form("new_sale_form"):
            if st.session_state['role'] == 'Super Admin':
                form_branch = st.number_input("Branch ID", min_value=1, step=1)
            else:
                form_branch = st.session_state['branch_id']
                st.info(f"Branch ID: {form_branch} (Auto-Assigned)")
                
            form_date = st.date_input("Sale Date")
            form_name = st.text_input("Customer Name")
            form_mobile = st.text_input("Mobile Number")
            form_product = st.selectbox("Product", ["DS", "DA", "BA", "FSD"])
            form_gross = st.number_input("Gross Sales Amount", min_value=0.0)
            form_status = st.selectbox("Status", ["Open", "Close"])
            
            submit_sale = st.form_submit_button("Save Sale Entry")
            
            if submit_sale == True:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                sql = "INSERT INTO customer_sales (branch_id, date, name, mobile_number, product_name, gross_sales, status) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                values = (form_branch, form_date, form_name, form_mobile, form_product, form_gross, form_status)
                
                cursor.execute(sql, values)
                conn.commit()
                conn.close()
                
                st.success(f"Sale for {form_name} successfully added!")

    elif choice == "Add Payment Split":
        st.header("Add a Payment")
        
        with st.form("new_payment_form"):
            pay_sale_id = st.number_input("Sale ID", min_value=1, step=1)
            pay_date = st.date_input("Payment Date")
            pay_amount = st.number_input("Amount Paid", min_value=1.0)
            pay_method = st.selectbox("Payment Method", ["Cash", "UPI", "Card"])
            
            submit_payment = st.form_submit_button("Save Payment Entry")
            
            if submit_payment == True:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                sql = "INSERT INTO payment_splits (sale_id, payment_date, amount_paid, payment_method) VALUES (%s, %s, %s, %s)"
                values = (pay_sale_id, pay_date, pay_amount, pay_method)
                
                cursor.execute(sql, values)
                conn.commit()
                conn.close()
                
                st.success("Payment saved! Received and pending amounts updated automatically.")

    elif choice == "Insights & Reporting":
        st.header("Business Insights & Reporting")
        
        conn = get_db_connection()
        user_role = st.session_state['role']
        user_branch = st.session_state['branch_id']

        st.subheader("Financial KPI Summary")
        
        if user_role == 'Super Admin':
            kpi_query = "SELECT SUM(gross_sales) as total_sales, SUM(received_amount) as total_rec, SUM(pending_amount) as total_pend FROM customer_sales"
        else:
            kpi_query = f"SELECT SUM(gross_sales) as total_sales, SUM(received_amount) as total_rec, SUM(pending_amount) as total_pend FROM customer_sales WHERE branch_id = {user_branch}"
        
        kpi_df = pd.read_sql(kpi_query, conn)
        
        grey_box_style = """
        <div style="background-color:#f4f6f9; padding:20px; border-radius:8px; border: 1px solid #d1d5db; text-align:center; box-shadow: 2px 2px 4px rgba(0,0,0,0.05);">
            <h4 style="margin:0; color:#4b5563; font-size:16px; font-weight:normal;">{title}</h4>
            <h2 style="margin:10px 0 0 0; color:#111827; font-size:26px;">₹ {value:,.2f}</h2>
        </div>
        """
        
        col1, col2, col3 = st.columns(3)
        
        sales_val = kpi_df['total_sales'].iloc[0]
        if sales_val == None: sales_val = 0
            
        rec_val = kpi_df['total_rec'].iloc[0]
        if rec_val == None: rec_val = 0
            
        pend_val = kpi_df['total_pend'].iloc[0]
        if pend_val == None: pend_val = 0

        col1.markdown(grey_box_style.format(title="Total Gross Sales", value=sales_val), unsafe_allow_html=True)
        col2.markdown(grey_box_style.format(title="Total Received", value=rec_val), unsafe_allow_html=True)
        col3.markdown(grey_box_style.format(title="Total Pending", value=pend_val), unsafe_allow_html=True)

        st.markdown("<br><hr>", unsafe_allow_html=True)
        st.subheader("Interactive Database Queries")
        
        q_options = [
            "1. Retrieve all customer sales",
            "2. Total gross sales",
            "3. Sales details with branch name",
            "4. Sales with pending amount > 5000",
            "5. Retrieve all records from the branches table",
            "6. Retrieve all records from the payment_splits table",
            "7. Display all sales with status = 'Open'",
            "8. Calculate the total received amount across all sales",
            "9. Calculate the total pending amount across all sales",
            "10. Count the total number of sales per branch",
            "11. Find the average gross sales amount",
            "12. Show branch-wise total gross sales",
            "13. Retrieve top 3 highest gross sales",
            "14. Find the branch with highest total gross sales",
            "15. Calculate payment method-wise total collection"
        ]
        
        selected_report = st.selectbox("Select Query to Execute", q_options)
        report_sql = ""
        
        if selected_report == "1. Retrieve all customer sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT * FROM customer_sales;"
            else:
                report_sql = f"SELECT * FROM customer_sales WHERE branch_id = {user_branch};"
                
        elif selected_report == "2. Total gross sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT SUM(gross_sales) as Total_Gross_Sales FROM customer_sales;"
            else:
                report_sql = f"SELECT SUM(gross_sales) as Total_Gross_Sales FROM customer_sales WHERE branch_id = {user_branch};"
                
        elif selected_report == "3. Sales details with branch name":
            if user_role == 'Super Admin':
                report_sql = "SELECT c.sale_id, c.name, b.branch_name, c.gross_sales FROM customer_sales c JOIN branches b ON c.branch_id = b.branch_id;"
            else:
                report_sql = f"SELECT c.sale_id, c.name, b.branch_name, c.gross_sales FROM customer_sales c JOIN branches b ON c.branch_id = b.branch_id WHERE c.branch_id = {user_branch};"
                
        elif selected_report == "4. Sales with pending amount > 5000":
            if user_role == 'Super Admin':
                report_sql = "SELECT sale_id, name, pending_amount FROM customer_sales WHERE pending_amount > 5000 ORDER BY pending_amount DESC;"
            else:
                report_sql = f"SELECT sale_id, name, pending_amount FROM customer_sales WHERE pending_amount > 5000 AND branch_id = {user_branch} ORDER BY pending_amount DESC;"
                
        elif selected_report == "5. Retrieve all records from the branches table":
            if user_role == 'Super Admin':
                report_sql = "SELECT * FROM branches;"
            else:
                report_sql = f"SELECT * FROM branches WHERE branch_id = {user_branch};"
                
        elif selected_report == "6. Retrieve all records from the payment_splits table":
            if user_role == 'Super Admin':
                report_sql = "SELECT * FROM payment_splits;"
            else:
                report_sql = f"SELECT p.* FROM payment_splits p JOIN customer_sales c ON p.sale_id = c.sale_id WHERE c.branch_id = {user_branch};"

        elif selected_report == "7. Display all sales with status = 'Open'":
            if user_role == 'Super Admin':
                report_sql = "SELECT * FROM customer_sales WHERE status = 'Open';"
            else:
                report_sql = f"SELECT * FROM customer_sales WHERE status = 'Open' AND branch_id = {user_branch};"

        elif selected_report == "8. Calculate the total received amount across all sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT SUM(received_amount) as Total_Received FROM customer_sales;"
            else:
                report_sql = f"SELECT SUM(received_amount) as Total_Received FROM customer_sales WHERE branch_id = {user_branch};"

        elif selected_report == "9. Calculate the total pending amount across all sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT SUM(pending_amount) as Total_Pending FROM customer_sales;"
            else:
                report_sql = f"SELECT SUM(pending_amount) as Total_Pending FROM customer_sales WHERE branch_id = {user_branch};"

        elif selected_report == "10. Count the total number of sales per branch":
            if user_role == 'Super Admin':
                report_sql = "SELECT branch_id, COUNT(*) as Total_Sales FROM customer_sales GROUP BY branch_id;"
            else:
                report_sql = f"SELECT branch_id, COUNT(*) as Total_Sales FROM customer_sales WHERE branch_id = {user_branch} GROUP BY branch_id;"

        elif selected_report == "11. Find the average gross sales amount":
            if user_role == 'Super Admin':
                report_sql = "SELECT AVG(gross_sales) as Avg_Gross_Sales FROM customer_sales;"
            else:
                report_sql = f"SELECT AVG(gross_sales) as Avg_Gross_Sales FROM customer_sales WHERE branch_id = {user_branch};"

        elif selected_report == "12. Show branch-wise total gross sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT branch_id, SUM(gross_sales) as Total_Gross_Sales FROM customer_sales GROUP BY branch_id;"
            else:
                report_sql = f"SELECT branch_id, SUM(gross_sales) as Total_Gross_Sales FROM customer_sales WHERE branch_id = {user_branch} GROUP BY branch_id;"

        elif selected_report == "13. Retrieve top 3 highest gross sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3;"
            else:
                report_sql = f"SELECT * FROM customer_sales WHERE branch_id = {user_branch} ORDER BY gross_sales DESC LIMIT 3;"

        elif selected_report == "14. Find the branch with highest total gross sales":
            if user_role == 'Super Admin':
                report_sql = "SELECT branch_id, SUM(gross_sales) as Total_Sales FROM customer_sales GROUP BY branch_id ORDER BY Total_Sales DESC LIMIT 1;"
            else:
                report_sql = f"SELECT branch_id, SUM(gross_sales) as Total_Sales FROM customer_sales WHERE branch_id = {user_branch} GROUP BY branch_id;"

        elif selected_report == "15. Calculate payment method-wise total collection":
            if user_role == 'Super Admin':
                report_sql = "SELECT payment_method, SUM(amount_paid) as Total_Collection FROM payment_splits GROUP BY payment_method;"
            else:
                report_sql = f"SELECT p.payment_method, SUM(p.amount_paid) as Total_Collection FROM payment_splits p JOIN customer_sales c ON p.sale_id = c.sale_id WHERE c.branch_id = {user_branch} GROUP BY p.payment_method;"
 
        if st.button("Run Report"):
            report_data = pd.read_sql(report_sql, conn)
            st.dataframe(report_data, use_container_width=True)

        conn.close()

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in'] == False:
    login_page()
else:
    dashboard()

   