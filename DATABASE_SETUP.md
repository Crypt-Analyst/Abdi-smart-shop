# 🗄️ StockFlow Pro - Database Setup Guide

## 📋 Overview
Your StockFlow Pro system now connects to a **Supabase PostgreSQL** database in the cloud! This means your data will be stored securely online and accessible from anywhere.

## ⚡ Quick Setup (Automated)

### Option 1: Run the Setup Script (Recommended)
1. Open **PowerShell** in your project folder:
   ```powershell
   cd "c:\Users\Afronic\Desktop\Inventory\abdi_smart_shop"
   ```

2. Run the automated setup:
   ```powershell
   .\setup_database.bat
   ```

3. Follow the prompts to create an admin account

4. Start your server:
   ```powershell
   python manage.py runserver
   ```

## 🔧 Manual Setup (Step by Step)

### Step 1: Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### Step 2: Create Database Tables
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Create Admin Account
```powershell
python manage.py createsuperuser
```
Enter your details when prompted:
- **Username**: admin (or your preferred username)
- **Email**: your-email@example.com
- **Password**: (choose a strong password)

### Step 4: Start the Server
```powershell
python manage.py runserver
```

## 🌐 Access Your System

### Frontend (Customer View)
- **URL**: http://127.0.0.1:8000/
- **Demo Page**: Open `demo.html` in browser (works without server)

### Admin Panel (Management)
- **URL**: http://127.0.0.1:8000/admin/
- **Login**: Use the admin account you created
- **Features**: Add products, categories, suppliers, view sales

### Main Dashboard
- **URL**: http://127.0.0.1:8000/dashboard/
- **Features**: Analytics, inventory management, sales tracking

## 📊 Database Configuration

### Current Setup
```
Database Type: PostgreSQL (Supabase)
Host: aws-1-eu-north-1.pooler.supabase.com
Port: 6543
Database: postgres
User: postgres.qxetfvlqkbseelxczwec
```

### Security Features
- ✅ SSL connection required
- ✅ Password-protected access
- ✅ Environment variables for credentials
- ✅ Cloud-hosted for reliability

## 🏪 Sample Data

The setup script automatically creates:
- **6 Product Categories**: Electronics, Clothing, Food & Beverages, etc.
- **1 Sample Supplier**: Nairobi Wholesale Suppliers
- **2 Sample Products**: Samsung Galaxy Phone, HP Laptop
- **Realistic Kenyan pricing** in KES

## 🚨 Troubleshooting

### Problem: "No module named 'psycopg2'"
**Solution**:
```powershell
python -m pip install psycopg2-binary
```

### Problem: "Connection refused" or database errors
**Solution**:
1. Check your internet connection
2. Verify Supabase credentials are correct
3. Try restarting the server

### Problem: "Permission denied" errors
**Solution**:
```powershell
# Run PowerShell as Administrator
python manage.py migrate --run-syncdb
```

### Problem: Server won't start
**Solution**:
```powershell
# Check for port conflicts
python manage.py runserver 8001
```

## 📱 Mobile Access

Your system is responsive and works on:
- 📱 **Mobile phones** (Android/iPhone)
- 💻 **Tablets** (iPad/Android tablets)  
- 🖥️ **Desktop computers** (Windows/Mac/Linux)
- 🌐 **Any modern web browser**

## 🎯 Next Steps

1. **✅ Database Connected** - Your data is now stored in the cloud
2. **➡️ Add Your Products** - Use the admin panel to add inventory
3. **➡️ Start Recording Sales** - Begin tracking your business
4. **➡️ Monitor Analytics** - Use the dashboard for insights
5. **➡️ Export Reports** - Generate Excel reports for analysis

## 🔐 Security Best Practices

- Keep your admin password secure
- Don't share database credentials
- Regular backups (Supabase handles this automatically)
- Use strong passwords for all accounts

---

**🎊 Congratulations! Your professional inventory management system is now live with cloud database storage!**

Need help? Check the Django admin panel at `/admin/` for easy data management.