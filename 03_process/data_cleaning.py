"""
Data Cleaning Module for E-Commerce Analytics Case Study
Google Data Analytics Project
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class ECommerceDataCleaner:
    """
    Data cleaning pipeline following Google Data Analytics best practices.
    Documents all changes for reproducibility and audit purposes.
    """
    
    def __init__(self):
        self.changelog = []
        self.stats = {
            'original_rows': 0,
            'final_rows': 0,
            'columns_added': 0,
            'nulls_filled': 0,
            'duplicates_removed': 0
        }
    
    def generate_sample_data(self) -> Dict[str, pd.DataFrame]:
        """Generate sample e-commerce datasets"""
        np.random.seed(42)
        
        # Sessions data
        n_sessions = 10000
        sessions = pd.DataFrame({
            'session_id': [f'S{i:08d}' for i in range(n_sessions)],
            'user_id': [f'U{np.random.randint(1, 3000):06d}' for _ in range(n_sessions)],
            'session_date': [
                datetime(2024, 1, 1) + timedelta(days=np.random.randint(0, 365))
                for _ in range(n_sessions)
            ],
            'device': np.random.choice(['desktop', 'mobile', 'tablet'], n_sessions, p=[0.45, 0.45, 0.10]),
            'source': np.random.choice(['organic', 'paid', 'email', 'social', 'direct'], n_sessions, p=[0.30, 0.25, 0.15, 0.15, 0.15]),
            'landing_page': np.random.choice(['home', 'product', 'category', 'sale'], n_sessions),
            'pages_viewed': np.random.poisson(4, n_sessions) + 1,
            'time_on_site': np.random.exponential(180, n_sessions).astype(int),
            'added_to_cart': np.random.binomial(1, 0.25, n_sessions),
            'completed_purchase': np.zeros(n_sessions, dtype=int)
        })
        
        # Purchase completion (subset of cart adds)
        cart_indices = sessions[sessions['added_to_cart'] == 1].index
        purchase_indices = np.random.choice(cart_indices, size=int(len(cart_indices) * 0.35), replace=False)
        sessions.loc[purchase_indices, 'completed_purchase'] = 1
        
        # Add some nulls
        null_indices = np.random.choice(n_sessions, size=int(n_sessions * 0.02), replace=False)
        sessions.loc[null_indices[:len(null_indices)//2], 'device'] = None
        sessions.loc[null_indices[len(null_indices)//2:], 'source'] = None
        
        # Add duplicates
        duplicates = sessions.sample(50)
        sessions = pd.concat([sessions, duplicates], ignore_index=True)
        
        # Orders data
        n_orders = 3500
        orders = pd.DataFrame({
            'order_id': [f'O{i:08d}' for i in range(n_orders)],
            'user_id': [f'U{np.random.randint(1, 3000):06d}' for _ in range(n_orders)],
            'order_date': [
                datetime(2024, 1, 1) + timedelta(days=np.random.randint(0, 365))
                for _ in range(n_orders)
            ],
            'order_total': np.random.lognormal(4.5, 0.8, n_orders).round(2),
            'items_count': np.random.poisson(2, n_orders) + 1,
            'discount_applied': np.random.binomial(1, 0.3, n_orders),
            'discount_amount': np.zeros(n_orders),
            'shipping_cost': np.random.choice([0, 5.99, 9.99, 14.99], n_orders, p=[0.2, 0.4, 0.3, 0.1]),
            'payment_method': np.random.choice(['credit_card', 'paypal', 'apple_pay', 'bank_transfer'], n_orders, p=[0.5, 0.25, 0.15, 0.10]),
            'status': np.random.choice(['completed', 'shipped', 'delivered', 'returned'], n_orders, p=[0.1, 0.2, 0.65, 0.05])
        })
        
        # Calculate discount amounts
        orders.loc[orders['discount_applied'] == 1, 'discount_amount'] = (
            orders.loc[orders['discount_applied'] == 1, 'order_total'] * 
            np.random.uniform(0.1, 0.3, orders['discount_applied'].sum())
        ).round(2)
        
        # Customers data
        n_customers = 3000
        customers = pd.DataFrame({
            'user_id': [f'U{i:06d}' for i in range(1, n_customers + 1)],
            'signup_date': [
                datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1800))
                for _ in range(n_customers)
            ],
            'email_subscribed': np.random.binomial(1, 0.6, n_customers),
            'age_group': np.random.choice(['18-24', '25-34', '35-44', '45-54', '55+'], n_customers, p=[0.15, 0.30, 0.25, 0.20, 0.10]),
            'gender': np.random.choice(['M', 'F', 'Other', None], n_customers, p=[0.45, 0.45, 0.05, 0.05]),
            'location': np.random.choice(['Northeast', 'Southeast', 'Midwest', 'Southwest', 'West'], n_customers),
            'acquisition_channel': np.random.choice(['organic', 'paid', 'referral', 'social'], n_customers)
        })
        
        return {
            'sessions': sessions,
            'orders': orders,
            'customers': customers
        }
    
    def clean_sessions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean sessions data"""
        self.stats['original_rows'] = len(df)
        original_len = len(df)
        
        # 1. Remove duplicates
        df = df.drop_duplicates(subset=['session_id'])
        dups_removed = original_len - len(df)
        self.stats['duplicates_removed'] += dups_removed
        self._log('sessions', 'remove_duplicates', f'Removed {dups_removed} duplicate rows')
        
        # 2. Fill missing values
        if df['device'].isnull().any():
            null_count = df['device'].isnull().sum()
            df['device'] = df['device'].fillna('unknown')
            self.stats['nulls_filled'] += null_count
            self._log('sessions', 'fill_nulls', f'Filled {null_count} null device values with "unknown"')
        
        if df['source'].isnull().any():
            null_count = df['source'].isnull().sum()
            df['source'] = df['source'].fillna('direct')
            self.stats['nulls_filled'] += null_count
            self._log('sessions', 'fill_nulls', f'Filled {null_count} null source values with "direct"')
        
        # 3. Clean data types
        df['session_date'] = pd.to_datetime(df['session_date'])
        self._log('sessions', 'type_conversion', 'Converted session_date to datetime')
        
        # 4. Add derived columns
        df['bounce'] = (df['pages_viewed'] == 1).astype(int)
        df['day_of_week'] = df['session_date'].dt.day_name()
        df['month'] = df['session_date'].dt.month
        df['hour'] = np.random.randint(0, 24, len(df))  # Simulated
        self.stats['columns_added'] += 4
        self._log('sessions', 'add_columns', 'Added bounce, day_of_week, month, hour columns')
        
        # 5. Create funnel stages
        df['funnel_stage'] = 'visit'
        df.loc[df['pages_viewed'] > 1, 'funnel_stage'] = 'engaged'
        df.loc[df['added_to_cart'] == 1, 'funnel_stage'] = 'cart'
        df.loc[df['completed_purchase'] == 1, 'funnel_stage'] = 'purchase'
        self._log('sessions', 'add_columns', 'Added funnel_stage column')
        
        self.stats['final_rows'] = len(df)
        return df
    
    def clean_orders(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean orders data"""
        # 1. Convert date
        df['order_date'] = pd.to_datetime(df['order_date'])
        self._log('orders', 'type_conversion', 'Converted order_date to datetime')
        
        # 2. Calculate net total
        df['net_total'] = df['order_total'] - df['discount_amount'] + df['shipping_cost']
        self._log('orders', 'add_columns', 'Added net_total column')
        
        # 3. Flag high-value orders
        df['is_high_value'] = (df['order_total'] >= df['order_total'].quantile(0.9)).astype(int)
        self._log('orders', 'add_columns', 'Added is_high_value flag')
        
        # 4. Add time-based features
        df['order_month'] = df['order_date'].dt.month
        df['order_dow'] = df['order_date'].dt.day_name()
        df['is_weekend'] = df['order_date'].dt.dayofweek.isin([5, 6]).astype(int)
        self._log('orders', 'add_columns', 'Added order_month, order_dow, is_weekend columns')
        
        return df
    
    def clean_customers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean customers data"""
        # 1. Fill missing gender
        if df['gender'].isnull().any():
            null_count = df['gender'].isnull().sum()
            df['gender'] = df['gender'].fillna('Not Specified')
            self._log('customers', 'fill_nulls', f'Filled {null_count} null gender values')
        
        # 2. Convert dates
        df['signup_date'] = pd.to_datetime(df['signup_date'])
        self._log('customers', 'type_conversion', 'Converted signup_date to datetime')
        
        # 3. Calculate tenure
        df['tenure_days'] = (datetime.now() - df['signup_date']).dt.days
        df['tenure_months'] = (df['tenure_days'] / 30).astype(int)
        self._log('customers', 'add_columns', 'Added tenure_days and tenure_months columns')
        
        return df
    
    def create_rfm_segments(self, orders_df: pd.DataFrame, 
                            analysis_date: datetime = None) -> pd.DataFrame:
        """Create RFM (Recency, Frequency, Monetary) customer segments"""
        if analysis_date is None:
            analysis_date = orders_df['order_date'].max() + timedelta(days=1)
        
        # Calculate RFM metrics
        rfm = orders_df.groupby('user_id').agg({
            'order_date': lambda x: (analysis_date - x.max()).days,  # Recency
            'order_id': 'count',  # Frequency
            'order_total': 'sum'  # Monetary
        }).reset_index()
        
        rfm.columns = ['user_id', 'recency', 'frequency', 'monetary']
        
        # Create RFM scores (1-5)
        rfm['r_score'] = pd.qcut(rfm['recency'], 5, labels=[5, 4, 3, 2, 1])
        rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
        rfm['m_score'] = pd.qcut(rfm['monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
        
        rfm['rfm_score'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)
        
        # Create segments
        def segment_customer(row):
            if row['r_score'] >= 4 and row['f_score'] >= 4:
                return 'Champions'
            elif row['r_score'] >= 3 and row['f_score'] >= 3:
                return 'Loyal Customers'
            elif row['r_score'] >= 4 and row['f_score'] <= 2:
                return 'New Customers'
            elif row['r_score'] <= 2 and row['f_score'] >= 4:
                return 'At Risk'
            elif row['r_score'] <= 2 and row['f_score'] <= 2:
                return 'Lost'
            else:
                return 'Needs Attention'
        
        rfm['segment'] = rfm.apply(segment_customer, axis=1)
        
        self._log('rfm', 'create_segments', f'Created RFM segments for {len(rfm)} customers')
        
        return rfm
    
    def _log(self, dataset: str, action: str, details: str):
        """Log cleaning action"""
        self.changelog.append({
            'timestamp': datetime.now().isoformat(),
            'dataset': dataset,
            'action': action,
            'details': details
        })
    
    def get_changelog(self) -> pd.DataFrame:
        """Get changelog as DataFrame"""
        return pd.DataFrame(self.changelog)
    
    def print_summary(self):
        """Print cleaning summary"""
        print("\n" + "="*60)
        print("           DATA CLEANING SUMMARY")
        print("="*60)
        print(f"\nOriginal Rows: {self.stats['original_rows']:,}")
        print(f"Final Rows: {self.stats['final_rows']:,}")
        print(f"Duplicates Removed: {self.stats['duplicates_removed']:,}")
        print(f"Null Values Filled: {self.stats['nulls_filled']:,}")
        print(f"Columns Added: {self.stats['columns_added']}")
        
        print("\n" + "-"*60)
        print("CHANGELOG")
        print("-"*60)
        for entry in self.changelog:
            print(f"[{entry['dataset']:10}] {entry['action']:20} | {entry['details']}")


if __name__ == "__main__":
    cleaner = ECommerceDataCleaner()
    
    # Generate sample data
    print("Generating sample e-commerce data...")
    data = cleaner.generate_sample_data()
    
    # Clean each dataset
    print("Cleaning sessions data...")
    sessions_clean = cleaner.clean_sessions(data['sessions'])
    
    print("Cleaning orders data...")
    orders_clean = cleaner.clean_orders(data['orders'])
    
    print("Cleaning customers data...")
    customers_clean = cleaner.clean_customers(data['customers'])
    
    # Create RFM segments
    print("Creating RFM segments...")
    rfm = cleaner.create_rfm_segments(orders_clean)
    
    # Print summary
    cleaner.print_summary()
    
    # Save cleaned data
    sessions_clean.to_csv('data/processed/sessions_clean.csv', index=False)
    orders_clean.to_csv('data/processed/orders_clean.csv', index=False)
    customers_clean.to_csv('data/processed/customers_clean.csv', index=False)
    rfm.to_csv('data/processed/rfm_segments.csv', index=False)
    cleaner.get_changelog().to_csv('data/processed/changelog.csv', index=False)
    
    print("\n✅ Cleaned data saved to data/processed/")
    
    # Print sample metrics
    print("\n📊 QUICK STATS")
    print(f"  Sessions: {len(sessions_clean):,}")
    print(f"  Orders: {len(orders_clean):,}")
    print(f"  Customers: {len(customers_clean):,}")
    print(f"  Conversion Rate: {sessions_clean['completed_purchase'].mean():.1%}")
    print(f"  Cart Abandonment: {1 - (sessions_clean['completed_purchase'].sum() / sessions_clean['added_to_cart'].sum()):.1%}")
    print(f"  Average Order Value: ${orders_clean['order_total'].mean():.2f}")
