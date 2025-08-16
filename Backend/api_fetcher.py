import pandas as pd
import requests
import json
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database_setup import Company, BalanceSheet, ProfitLoss, CashFlow, Analysis, MLInsights
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Database setup
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# API Configuration
API_BASE_URL = "https://bluemutualfund.in/server/api/company.php"
API_KEY = "ghfkffu6378382826hhdjgk"

def load_company_list(excel_file="company_id.xlsx"):
    """Load company IDs from Excel file"""
    try:
        df = pd.read_excel(excel_file)
        # Assuming the company IDs are in the first column
        company_ids = df.iloc[:, 0].dropna().tolist()
        print(f"✅ Loaded {len(company_ids)} companies from Excel file")
        return company_ids
    except Exception as e:
        print(f"❌ Error loading Excel file: {e}")
        return []

def fetch_company_data(company_id):
    """Fetch data for a single company from API"""
    try:
        url = f"{API_BASE_URL}?id={company_id}&api_key={API_KEY}"
        print(f"🔄 Fetching data for {company_id}...")
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        print(f"✅ Successfully fetched data for {company_id}")
        return data
        
    except requests.exceptions.RequestException as e:
        print(f"❌ API request failed for {company_id}: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON response for {company_id}: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error for {company_id}: {e}")
        return None

def save_company_to_db(session, company_data):
    """Save company basic info to database"""
    try:
        company_info = company_data.get('company', {})
        
        # Check if company already exists
        existing = session.query(Company).filter(Company.id == company_info.get('id')).first()
        if existing:
            print(f"⚠️  Company {company_info.get('id')} already exists, skipping...")
            return
        
        company = Company(
            id=company_info.get('id'),
            company_name=company_info.get('company_name'),
            company_logo=company_info.get('company_logo'),
            about_company=company_info.get('about_company'),
            website=company_info.get('website'),
            nse_profile=company_info.get('nse_profile'),
            bse_profile=company_info.get('bse_profile'),
            face_value=float(company_info.get('face_value', 0)),
            book_value=float(company_info.get('book_value', 0)),
            roce_percentage=float(company_info.get('roce_percentage', 0)),
            roe_percentage=float(company_info.get('roe_percentage', 0))
        )
        
        session.add(company)
        print(f"✅ Company {company_info.get('id')} saved to database")
        
    except Exception as e:
        print(f"❌ Error saving company data: {e}")

def save_financial_data_to_db(session, company_id, financial_data):
    """Save financial data to database"""
    try:
        # Save Balance Sheet data
        for item in financial_data.get('balancesheet', []):
            balance_sheet = BalanceSheet(
                company_id=company_id,
                year=item.get('year'),
                equity_capital=float(item.get('equity_capital', 0)),
                reserves=float(item.get('reserves', 0)),
                borrowings=float(item.get('borrowings', 0)),
                other_liabilities=float(item.get('other_liabilities', 0)),
                total_liabilities=float(item.get('total_liabilities', 0)),
                fixed_assets=float(item.get('fixed_assets', 0)),
                cwip=float(item.get('cwip', 0)),
                investments=float(item.get('investments', 0)),
                other_asset=float(item.get('other_asset', 0)),
                total_assets=float(item.get('total_assets', 0))
            )
            session.add(balance_sheet)
        
        # Save Profit & Loss data
        for item in financial_data.get('profitandloss', []):
            profit_loss = ProfitLoss(
                company_id=company_id,
                year=item.get('year'),
                sales=float(item.get('sales', 0)),
                expenses=float(item.get('expenses', 0)),
                operating_profit=float(item.get('operating_profit', 0)),
                opm_percentage=float(item.get('opm_percentage', 0)),
                other_income=float(item.get('other_income', 0)),
                interest=float(item.get('interest', 0)),
                depreciation=float(item.get('depreciation', 0)),
                profit_before_tax=float(item.get('profit_before_tax', 0)),
                tax_percentage=float(item.get('tax_percentage', 0)) if item.get('tax_percentage') else None,
                net_profit=float(item.get('net_profit', 0)),
                eps=float(item.get('eps', 0)),
                dividend_payout=float(item.get('dividend_payout', 0)) if item.get('dividend_payout') else None
            )
            session.add(profit_loss)
        
        # Save Cash Flow data
        for item in financial_data.get('cashflow', []):
            cash_flow = CashFlow(
                company_id=company_id,
                year=item.get('year'),
                operating_activity=float(item.get('operating_activity', 0)),
                investing_activity=float(item.get('investing_activity', 0)),
                financing_activity=float(item.get('financing_activity', 0)),
                net_cash_flow=float(item.get('net_cash_flow', 0))
            )
            session.add(cash_flow)
        
        # Save Analysis data
        for item in financial_data.get('analysis', []):
            analysis = Analysis(
                company_id=company_id,
                compounded_sales_growth=item.get('compounded_sales_growth'),
                compounded_profit_growth=item.get('compounded_profit_growth'),
                stock_price_cagr=item.get('stock_price_cagr'),
                roe=item.get('roe')
            )
            session.add(analysis)
        
        print(f"✅ Financial data for {company_id} saved to database")
        
    except Exception as e:
        print(f"❌ Error saving financial data for {company_id}: {e}")

def fetch_and_store_all_companies(limit=None):
    """Fetch data for all companies and store in database"""
    # Load company list
    company_ids = load_company_list()
    
    if not company_ids:
        print("❌ No companies found in Excel file")
        return
    
    # Limit companies for testing
    if limit:
        company_ids = company_ids[:limit]
        print(f"🔄 Processing first {limit} companies for testing...")
    
    session = SessionLocal()
    successful_fetches = 0
    failed_fetches = 0
    
    try:
        for i, company_id in enumerate(company_ids, 1):
            print(f"\n[{i}/{len(company_ids)}] Processing {company_id}")
            
            # Fetch data from API
            company_data = fetch_company_data(company_id)
            
            if company_data:
                # Save to database
                save_company_to_db(session, company_data)
                save_financial_data_to_db(session, company_id, company_data.get('data', {}))
                
                # Commit changes
                session.commit()
                successful_fetches += 1
                
                # Rate limiting - wait 1 second between requests
                time.sleep(1)
            else:
                failed_fetches += 1
                print(f"⚠️  Skipping {company_id} due to API error")
        
        print(f"\n📊 Summary:")
        print(f"✅ Successfully processed: {successful_fetches} companies")
        print(f"❌ Failed: {failed_fetches} companies")
        
    except Exception as e:
        print(f"❌ Error during batch processing: {e}")
        session.rollback()
    finally:
        session.close()

# Test with single company
def test_single_company(company_id="TCS"):
    """Test API fetching with a single company"""
    print(f"🧪 Testing API fetch for {company_id}...")
    
    session = SessionLocal()
    try:
        data = fetch_company_data(company_id)
        if data:
            save_company_to_db(session, data)
            save_financial_data_to_db(session, company_id, data.get('data', {}))
            session.commit()
            print(f"✅ Test successful for {company_id}")
        else:
            print(f"❌ Test failed for {company_id}")
    except Exception as e:
        print(f"❌ Test error: {e}")
        session.rollback()
    finally:
        session.close()

def fetch_custom_company(company_id):
    """Fetch data for any custom company ID"""
    print(f"🔄 Fetching data for {company_id}...")
    
    session = SessionLocal()
    try:
        data = fetch_company_data(company_id)
        if data:
            save_company_to_db(session, data)
            save_financial_data_to_db(session, company_id, data.get('data', {}))
            session.commit()
            print(f"✅ Successfully processed {company_id}")
            return True
        else:
            print(f"❌ Failed to fetch data for {company_id}")
            return False
    except Exception as e:
        print(f"❌ Error processing {company_id}: {e}")
        session.rollback()
        return False
    finally:
        session.close()

def fetch_multiple_companies(company_ids):
    """Fetch data for multiple company IDs"""
    successful = 0
    failed = 0
    
    for i, company_id in enumerate(company_ids, 1):
        print(f"\n[{i}/{len(company_ids)}] Processing {company_id}")
        if fetch_custom_company(company_id):
            successful += 1
        else:
            failed += 1
        
        # Rate limiting
        time.sleep(1)
    
    print(f"\n📊 Summary:")
    print(f"✅ Successfully processed: {successful} companies")
    print(f"❌ Failed: {failed} companies")

if __name__ == "__main__":
    print("🚀 API Data Fetcher")
    print("\nChoose an option:")
    print("1. Fetch single company (enter company ID)")
    print("2. Fetch multiple companies (enter comma-separated IDs)")
    print("3. Fetch from Excel file")
    print("4. Test with TCS")
    
    choice = input("Enter choice (1/2/3/4): ")
    
    if choice == "1":
        company_id = input("Enter company ID (e.g., TCS, HDFCBANK, DMART): ").upper()
        fetch_custom_company(company_id)
    
    elif choice == "2":
        companies_input = input("Enter company IDs separated by commas (e.g., TCS,HDFCBANK,DMART): ")
        company_ids = [id.strip().upper() for id in companies_input.split(',')]
        fetch_multiple_companies(company_ids)
    
    elif choice == "3":
        limit = input("Enter number of companies to fetch from Excel (or 'all'): ")
        if limit.lower() == 'all':
            fetch_and_store_all_companies()
        else:
            try:
                limit_num = int(limit)
                fetch_and_store_all_companies(limit=limit_num)
            except ValueError:
                print("❌ Invalid number entered")
    
    elif choice == "4":
        fetch_custom_company("TCS")
    
    else:
        print("❌ Invalid choice!")