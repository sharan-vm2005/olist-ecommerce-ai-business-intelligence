# Olist E-Commerce Analytics & GenAI Business Intelligence

An end-to-end e-commerce analytics project combining Python ETL, PostgreSQL, SQL, Power BI, and a GenAI-powered Business Insights Assistant.

## Project Overview

This project transforms raw e-commerce data into a structured analytics database, interactive dashboards, and conversational business insights.

The goal is to demonstrate practical data engineering, analytics, data quality validation, and business intelligence skills.

## Architecture

Raw CSV Data  
↓  
Python ETL & Data Validation  
↓  
Staging Tables in PostgreSQL  
↓  
Analytics Star Schema  
↓  
SQL Business Analysis  
↓  
Power BI Dashboard + GenAI Business Insights Assistant

## Tech Stack

- Python
- PostgreSQL
- SQL
- Power BI
- Pandas
- Pytest
- FastAPI
- Streamlit
- Google Gemini API

## Power BI Dashboard Preview

### Executive Overview

![Executive Overview](screenshots/executive_overview.png)

### Product & Customer Insights

![Product & Customer Insights](screenshots/product_customer_insights.png)

### Delivery & Customer Experience

![Delivery & Customer Experience](screenshots/delivery_customer_experience.png)

## Key Features

- Data profiling and quality checks
- Data cleaning and staging using Python
- PostgreSQL analytics schema with fact and dimension tables
- SQL-based business analysis
- Power BI dashboards for sales, products, customers, and delivery performance
- GenAI assistant that answers selected business questions using database results
- Automated tests for staging data validation

## Business Metrics

The analytics dataset contains approximately:

- 98,666 orders
- 112,650 order items
- 95,420 unique customers

Product revenue is calculated using the sum of order item prices.

**Note:** Product revenue is not the same as total payment value.

## GenAI Business Insights Assistant

The assistant uses Streamlit for the interface, FastAPI for backend endpoints, PostgreSQL for business data, and Google Gemini for generating natural-language insights.

It supports selected business questions such as:

- Which product categories generate the most revenue?
- Which customer states generate the most revenue?
- What is the overall business summary?

The assistant uses predefined database query functions rather than allowing the AI to execute arbitrary SQL.
## Repository Structure

```text
olist-ecommerce-ai-business-intelligence/
|
|-- dashboard/
|   |-- Olist_Ecommerce_Analytics.pbix
|
|-- docs/
|   |-- data_quality_report.md
|
|-- genai_assistant/
|   |-- app/
|   |   |-- __init__.py
|   |   |-- assistant_service.py
|   |   |-- database.py
|   |   |-- gemini_service.py
|   |   |-- list_models.py
|   |   |-- main.py
|   |   |-- queries.py
|   |
|   |-- streamlit_app.py
|   |-- requirements.txt
|   |-- .env.example
|
|-- screenshots/
|   |-- executive_overview.png
|   |-- product_customer_insights.png
|   |-- delivery_customer_experience.png
|
|-- sql/
|   |-- 01_create_analytics_schema.sql
|
|-- src/
|   |-- investigate_order_flags.py
|   |-- load_staging_to_postgres.py
|   |-- staging_category_translation.py
|   |-- staging_customers.py
|   |-- staging_order_items.py
|   |-- staging_order_payments.py
|   |-- staging_products.py
|   |-- staging_reviews.py
|   |-- staging_sellers.py
|   |-- stg_orders.py
|
|-- tests/
|   |-- test_staging_data.py
|
|-- .gitignore
|-- README.md

```






## Setup and Installation

Follow these steps to set up the project locally.

### Prerequisites

Install the following tools before starting:

- Python 3.10 or later
- PostgreSQL
- pgAdmin 4 or another PostgreSQL client
- Git
- Power BI Desktop (for viewing the dashboard)
- Google Gemini API key (for AI-generated business insights)

### 1. Clone the Repository

Open a terminal and run:

```bash
git clone https://github.com/sharan-vm2005/olist-ecommerce-ai-business-intelligence.git
cd olist-ecommerce-ai-business-intelligence
```

### 2. Download the Olist Dataset

Download the Brazilian Olist E-Commerce dataset from Kaggle:

[Download Olist Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

Extract the CSV files locally.

The raw dataset is not included in this GitHub repository because of its size.

Place the downloaded CSV files in the local data directory expected by the ETL scripts.

### 3. Set Up PostgreSQL

Install PostgreSQL and start the database server.

Create a database for the project:

```sql
CREATE DATABASE olist_analytics;
```

Connect to the newly created database using pgAdmin or your PostgreSQL client.

Execute the analytics schema script:

```text
sql/01_create_analytics_schema.sql
```

This creates the analytics schema and the required fact and dimension tables.

Configure your PostgreSQL connection details for the Python ETL scripts and GenAI assistant.

### 4. Set Up the Python Environment

Navigate to the GenAI assistant directory:

```bash
cd genai_assistant
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file inside the `genai_assistant` directory.

Use `.env.example` as the configuration template.

Set your PostgreSQL credentials and Google Gemini API key:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=olist_analytics
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password

GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder values with your own credentials.

**Never upload your actual `.env` file, database password, or API key to GitHub.**

### 6. Run the Data Pipeline

After downloading the dataset and configuring PostgreSQL:

1. Run the Python staging scripts from the project source directory.
2. Perform data cleaning and validation.
3. Load the processed staging data into PostgreSQL.
4. Build the analytics tables.
5. Verify the loaded data using SQL queries.

The pipeline transforms raw e-commerce data into a structured analytics model for business reporting.

### 7. Run the GenAI Business Insights Assistant

From the `genai_assistant` directory, start the Streamlit application:

```bash
streamlit run streamlit_app.py
```

The application opens in your browser.

The assistant retrieves business data through predefined PostgreSQL query functions and uses Google Gemini to generate natural-language insights.

### 8. Run the FastAPI Backend

From the `genai_assistant` directory, run:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available locally at:

```text
http://127.0.0.1:8000
```

FastAPI interactive documentation:

```text
http://127.0.0.1:8000/docs
```

### 9. Explore the Power BI Dashboard

Open the Power BI dashboard file:

```text
dashboard/Olist_Ecommerce_Analytics.pbix
```

Use Power BI Desktop to explore the dashboard pages, KPIs, visualizations, and business insights.

## Testing

The project includes automated tests for staging data validation.

Run the tests from the project root:

```bash
pytest
```

These tests help verify data quality and expected validation behavior during the staging process.

## Data Quality Documentation

Data profiling, cleaning, validation, and investigation results are documented in:

[Data Quality Report](docs/data_quality_report.md)

The report describes the checks performed to improve data reliability before business analysis.

## Important Notes

- Raw CSV datasets are not included in the repository and must be downloaded separately.
- PostgreSQL must be installed and configured locally to run the data pipeline and assistant.
- A valid Google Gemini API key is required for AI-generated responses.
- The GenAI assistant supports selected predefined business question categories rather than unrestricted natural-language SQL.
- The Power BI dashboard is included as a `.pbix` file for local exploration.
- The project is a portfolio demonstration and is not currently deployed as a public cloud application.

## Notes

- Raw datasets and credentials are intentionally excluded from this repository.
- A Google Gemini API key and local PostgreSQL setup are required to run the assistant.
- This project is a portfolio demonstration and is not deployed as a public cloud application.

## Testing
Run the data validation tests from the project root:
pytest


These tests help verify staging data quality and expected validation behavior.
## Data Quality
Data quality checks are performed during the staging and transformation process.

The project includes a data quality report documenting profiling, validation, cleaning, and investigation of data issues.

See:

docs/data_quality_report.md
## Limitations
- The project is not deployed as a public cloud application.
- Running the pipeline requires a local PostgreSQL setup and the separately downloaded dataset.
- The GenAI assistant currently supports selected predefined business question categories rather than unrestricted natural-language SQL.
- Google Gemini API access is required for AI-generated interpretations.
- The dashboard is provided as a Power BI .pbix file and screenshots.

## Future Improvements
- Expand supported business questions in the GenAI assistant
- Add more automated ETL and integration tests
- Improve pipeline orchestration
- Add more advanced customer and product analytics
- Explore deployment options for interactive portfolio demonstration

## Author

Author
Sharan V M

Python | SQL | PostgreSQL | Power BI | Data Analytics | ETL | GenAI

GitHub: sharan-vm2005