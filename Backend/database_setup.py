import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# Database connection
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Create engine and base
engine = create_engine(DATABASE_URL)
Base = declarative_base()

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Table Models
class Company(Base):
    __tablename__ = 'companies'
    
    id = Column(String, primary_key=True)  # TCS, HDFCBANK, etc.
    company_name = Column(String)
    company_logo = Column(String)
    about_company = Column(Text)
    website = Column(String)
    nse_profile = Column(String)
    bse_profile = Column(String)
    face_value = Column(Float)
    book_value = Column(Float)
    roce_percentage = Column(Float)
    roe_percentage = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class BalanceSheet(Base):
    __tablename__ = 'balance_sheet'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(String)
    year = Column(String)
    equity_capital = Column(Float)
    reserves = Column(Float)
    borrowings = Column(Float)
    other_liabilities = Column(Float)
    total_liabilities = Column(Float)
    fixed_assets = Column(Float)
    cwip = Column(Float)
    investments = Column(Float)
    other_asset = Column(Float)
    total_assets = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class ProfitLoss(Base):
    __tablename__ = 'profit_loss'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(String)
    year = Column(String)
    sales = Column(Float)
    expenses = Column(Float)
    operating_profit = Column(Float)
    opm_percentage = Column(Float)
    other_income = Column(Float)
    interest = Column(Float)
    depreciation = Column(Float)
    profit_before_tax = Column(Float)
    tax_percentage = Column(Float)
    net_profit = Column(Float)
    eps = Column(Float)
    dividend_payout = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class CashFlow(Base):
    __tablename__ = 'cash_flow'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(String)
    year = Column(String)
    operating_activity = Column(Float)
    investing_activity = Column(Float)
    financing_activity = Column(Float)
    net_cash_flow = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class Analysis(Base):
    __tablename__ = 'analysis'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(String)
    compounded_sales_growth = Column(String)
    compounded_profit_growth = Column(String)
    stock_price_cagr = Column(String)
    roe = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class MLInsights(Base):
    __tablename__ = 'ml_insights'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(String)
    pros = Column(Text)
    cons = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create all tables
def create_tables():
    try:
        Base.metadata.create_all(engine)
        print("✅ All tables created successfully!")
        print("Tables created:")
        print("- companies")
        print("- balance_sheet") 
        print("- profit_loss")
        print("- cash_flow")
        print("- analysis")
        print("- ml_insights")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")

# Test database connection
def test_connection():
    try:
        engine.connect()
        print("✅ Database connection successful!")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing database connection...")
    if test_connection():
        print("Creating database tables...")
        create_tables()
    else:
        print("Please check your database credentials in .env file")