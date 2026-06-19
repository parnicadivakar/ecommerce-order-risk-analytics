
# E-Commerce Order Risk Analytics

## Project Overview

E-Commerce businesses often face challenges such as delayed deliveries, customer dissatisfaction, and operational inefficiencies. These issues are usually identified only after customer complaints occur, resulting in revenue loss and poor customer experience.

This project was developed to analyze historical e-commerce transactions and identify potentially risky orders before delivery completion using data analytics, business intelligence, and machine learning.


# STAR Framework

## Situation

An e-commerce company needs to monitor delivery performance, customer satisfaction, and operational risks across thousands of orders. The business lacks a centralized system to identify potentially risky orders and take proactive action.

## Task

Develop an end-to-end analytics solution that can:

* Integrate data from multiple business sources
* Analyze customer satisfaction and delivery performance
* Identify high-risk orders
* Support business decision-making through dashboards
* Predict order risk using machine learning

## Action

### Data Engineering

* Imported and managed Olist Brazilian E-Commerce data in PostgreSQL
* Integrated customer, order, seller, product, and review datasets
* Created a master analytical dataset using SQL

### Feature Engineering

Developed business features including:

* Order Value
* Delivery Delay Days
* Delivery Status
* Customer Satisfaction
* Risk Level

### Exploratory Data Analysis

Performed EDA using Python to analyze:

* Delivery performance
* Customer satisfaction
* Risk distribution
* Freight cost patterns
* Product category trends
* State-wise risk patterns

### Business Intelligence

Developed interactive Power BI dashboards:

* Executive Summary
* Order Risk Analytics
* Customer Satisfaction Analytics
* Delivery Performance Analytics

### Machine Learning

Built an XGBoost classification model to predict:

* Low Risk Orders
* Medium Risk Orders
* High Risk Orders

### Application Development

Developed an interactive Streamlit-based Risk Intelligence Platform that combines:

* Business dashboards
* Risk monitoring
* Machine learning predictions
* Decision-support recommendations

---

## Result

* Analyzed 99,441+ e-commerce orders
* Created a centralized analytical dataset for reporting and prediction
* Identified delivery delays as a major contributor to customer dissatisfaction
* Developed an end-to-end risk analytics framework
* Enabled proactive identification of potentially risky orders
* Combined SQL, Analytics, BI, Machine Learning, and Streamlit into a single business solution

---

# Technology Stack

### Database

* PostgreSQL
* SQL

### Data Analytics

* Python
* Pandas
* NumPy

### Visualization

* Power BI
* Matplotlib
* Seaborn
* Plotly

### Machine Learning

* Scikit-Learn
* XGBoost

### Application Development

* Streamlit

---

# Project Workflow

Olist Brazilian E-Commerce Dataset
→ PostgreSQL Database
→ SQL Analytics & Feature Engineering
→ Master Analytical Dataset
→ Exploratory Data Analysis
→ Power BI Dashboards
→ XGBoost Risk Prediction Model
→ Streamlit Risk Intelligence Platform

---

# Business Value

* Identify potentially risky orders early
* Improve delivery performance monitoring
* Enhance customer satisfaction
* Support proactive business decision-making
* Reduce operational and service-related risks

M.Sc. Data Science

