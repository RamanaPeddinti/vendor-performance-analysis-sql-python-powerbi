import pandas as pd
import sqlite3
import logging
from ingestion import ingest_db
logging.basicConfig(
    filename="logs/get_vendor_summary.log",
    level = logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode = "a"
)
def create_vendor_summary(conn):
    "This function will merge different tables to create summary table of the vendor and adding new columns to the data"
    Vendor_Sales_Summary = pd.read_sql_query("""with Freight_Summary as(
    select
    VendorNumber,
    sum(Freight) as Freight_Cost
    from vendor_invoice
    group by VendorNumber
    ),

    Purchase_Summary as (
    select
    p.VendorNumber,
    p.VendorName,
    p.Brand,
    p.Description,
    p.PurchasePrice,
    pp.Price as ActaulPrice,
    pp.Volume,
    sum(p.Quantity) as Total_Purchase_Quantity,
    sum(p.Dollars) as Total_Purchase_Dollars
    from purchases p
    join purchase_prices pp
    on p.Brand=pp.Brand
    where p.PurchasePrice > 0
    group by p.VendorNumber,p.VendorName,p.Brand,p.Description,p.PurchasePrice,pp.Price,pp.Volume
    ),

    Sales_Summary as (
    select
    VendorNo,
    Brand,
    sum(SalesQuantity) as Total_Sales_Quantity,
    sum(SalesDollars) as Total_Sales_Dollars,
    sum(SalesPrice) as Total_Sales_Price,
    sum(ExciseTax) as Total_Excise_Tax
    from sales
    group by VendorNo,Brand
    )

    select
    ps.VendorNumber,
    ps.VendorName,
    ps.Brand,
    ps.Description,
    ps.PurchasePrice,
    ps.ActaulPrice,
    ps.Volume,
    ps.Total_Purchase_Quantity,
    ps.Total_Purchase_Dollars,
    ss.Total_Sales_Quantity,
    ss.Total_Sales_Dollars,
    ss.Total_Sales_Price,
    ss.Total_Excise_Tax,
    fs.Freight_Cost
    from Purchase_Summary ps
    left join
    Sales_Summary ss
    on ps.VendorNumber = ss.VendorNo
    and ps.Brand = ss.Brand
    left join
    Freight_Summary fs
    on ps.VendorNumber = fs.VendorNumber
    order by ps.Total_Purchase_Dollars desc""",conn)
    return Vendor_Sales_Summary

def clean_data(df):
    df['Volume'] = df['Volume'].astype('float64')#changing data type frim object to float
    df.fillna(0,inplace=True)#filling na values with o for accuracy
    df['VendorName']=df['VendorName'].str.strip()#deleting unwanted spaces
    df['Description']=df['Description'].str.strip()#""""""""""""""""""
    
    #creating new columns for better analysis
    Vendor_Sales_Summary['Gross_Profit']=Vendor_Sales_Summary['Total_Sales_Dollars']-Vendor_Sales_Summary['Total_Purchase_Dollars']
    Vendor_Sales_Summary['Profit_Margin']=(Vendor_Sales_Summary['Gross_Profit']/Vendor_Sales_Summary['Total_Sales_Dollars'])*100
    Vendor_Sales_Summary['Stock_Turnover']=Vendor_Sales_Summary['Total_Sales_Quantity']/Vendor_Sales_Summary['Total_Purchase_Quantity']
    Vendor_Sales_Summary['Sales_to_PurchaseRatio']=Vendor_Sales_Summary['Total_Sales_Dollars']/Vendor_Sales_Summary['Total_Purchase_Dollars']
    return df


if__name__ == '__main__':
    
    conn = sqlite3.connect('inventory.db')
    
    logging.info("Creating Vendor Summary Table.....')
    summary_df = create_vendor_summary(conn)
    logging.info(summary_df.head())
                 
                 
    logging.info("Cleanin data.....')
    summary_df = clean_data(summary_df)
    logging.info(clean_df.head())
                 
                 
    logging.info("Ingesting data.....')
    ingest_db(clean_db,'vendor_sales_summary',conn)
    logging.info('completed')
                 
                 
                 
























