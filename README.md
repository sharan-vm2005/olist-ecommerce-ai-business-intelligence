\# Olist E-Commerce Analytics \& GenAI Business Intelligence



An end-to-end e-commerce analytics project combining Python ETL, PostgreSQL, SQL, Power BI, and a GenAI-powered Business Insights Assistant.



\## Project Overview



This project transforms raw e-commerce data into a structured analytics database, interactive dashboards, and conversational business insights.



The goal is to demonstrate practical data engineering, analytics, data quality validation, and business intelligence skills.



\## Architecture



Raw CSV Data  

↓  

Python ETL \& Data Validation  

↓  

Staging Tables in PostgreSQL  

↓  

Analytics Star Schema  

↓  

SQL Business Analysis  

↓  

Power BI Dashboard + GenAI Business Insights Assistant



\## Tech Stack



\- Python

\- PostgreSQL

\- SQL

\- Power BI

\- Pandas

\- Pytest

\- FastAPI

\- Streamlit

\- Google Gemini API



\## Power BI Dashboard Preview



\### Executive Overview



!\[Executive Overview](screenshots/executive\_overview.png)



\### Product \& Customer Insights



!\[Product \& Customer Insights](screenshots/product\_customer\_insights.png)



\### Delivery \& Customer Experience



!\[Delivery \& Customer Experience](screenshots/delivery\_customer\_experience.png)



\## Key Features



\- Data profiling and quality checks

\- Data cleaning and staging using Python

\- PostgreSQL analytics schema with fact and dimension tables

\- SQL-based business analysis

\- Power BI dashboards for sales, products, customers, and delivery performance

\- GenAI assistant that answers selected business questions using database results

\- Automated tests for staging data validation



\## Business Metrics



The analytics dataset contains approximately:



\- 98,666 orders

\- 112,650 order items

\- 95,420 unique customers



Product revenue is calculated using the sum of order item prices.



\*\*Note:\*\* Product revenue is not the same as total payment value.



\## GenAI Business Insights Assistant



The assistant uses Streamlit for the interface, FastAPI for backend endpoints, PostgreSQL for business data, and Google Gemini for generating natural-language insights.



It supports selected business questions such as:



\- Which product categories generate the most revenue?

\- Which customer states generate the most revenue?

\- What is the overall business summary?



The assistant uses predefined database query functions rather than allowing the AI to execute arbitrary SQL.



\## Repository Structure



\- `src/` — Python ETL and data processing scripts

\- `sql/` — Analytics schema SQL

\- `tests/` — Data validation tests

\- `docs/` — Data quality documentation

\- `dashboard/` — Power BI dashboard

\- `genai\_assistant/` — GenAI assistant application



\## Setup



1\. Clone this repository.

2\. Download the Olist dataset separately and place the CSV files in the expected local data folder.

3\. Create a PostgreSQL database and configure the analytics schema.

4\. Install Python dependencies.

5\. Configure environment variables using `genai\_assistant/.env.example`.

6\. Run the ETL scripts and load the analytics data.

7\. Launch the GenAI assistant.



Detailed setup instructions will be added as the project documentation is finalized.



\## Notes



\- Raw datasets and credentials are intentionally excluded from this repository.

\- A Google Gemini API key and local PostgreSQL setup are required to run the assistant.

\- This project is a portfolio demonstration and is not deployed as a public cloud application.



\## Author



Data Analytics | Python | SQL | Power BI | PostgreSQL | GenAI

