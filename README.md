🩺 MEDX

A Red & Green smart pharmacy console built with Streamlit, featuring a high-definition cursor-interactive 3D stage and JSON-backed inventory, FEFO billing, expiry tracking, and customer purchase reports.

Overview

MEDX transforms a terminal-based medical store manager into a modern, sidebar-driven pharmacy dashboard. It keeps 100% compatibility with medical.json while adding a cursor-driven 3D WebGL showcase—featuring a glossy red-and-green capsule, an emerald-rimmed tablet with an embossed red cross, and a glass syrup bottle—that tilts, illuminates, orbits, and spins directly in response to your mouse.

Key Features

Cursor-Driven 3D Pharmacy Stage: Move your cursor to tilt and illuminate the 3D capsule, tablet, and syrup bottle, drag to orbit, scroll to zoom, and click any model to spin it and inspect live matching stock counts from medical.json (includes an automatic HiDPI Canvas fallback when offline).

Point of Sale & FEFO Billing: Dispense medicines sorted automatically by nearest expiry date first (First Expired, First Out), apply discounts up to 20%, link sales to registered customers, and preview or download formatted .txt bills.

Inventory & Batch Stock Control: Add new medicine batches, automatically merge quantities for existing name + batch combinations (with expiry-mismatch protection and optional MRP updates), restock active batches, and safely delete batches with confirmation.

Expiry Watch: Instantly separate expired batches from near-expiry stock (expiring within 30 days) with live Red & Green pulse alerts on the main counter.

Customer Hub & Reports: Register customers by phone number, inspect full purchase histories and total spend, and save or download formatted customer_<phone>.txt purchase reports.

One-Click Sample Data: Populate realistic sample medicines and customer profiles from the sidebar to explore every workspace immediately.

Workspace Pages

Workspace

What You Can Do

🏥 Counter & POS

Interact with the 3D cursor stage, monitor live stock/expiry pulse cards, dispense medicines, and generate bills

📦 Inventory

View all medicine batches with status badges and search by name, batch number, or ID (sorted by nearest expiry)

➕ Add / Restock / Delete

Register new batches, add stock to non-expired batches, update MRP, or delete batches

⚠️ Expiry Watch

Review expired medicines and batches expiring within the next 30 days side by side

👥 Customer Hub

Register customers, browse the directory, inspect purchase history, and export .txt customer reports

Tech Stack

Layer

Technology

Purpose

Frontend & App

Streamlit

Multi-page sidebar console, forms, data tables, and downloads

3D Interaction

Three.js (WebGL) + HTML5 Canvas fallback

High-definition cursor-reactive 3D capsule, tablet, and syrup models

Backend Logic

Python (datetime, pathlib, json)

Batch validation, FEFO sorting, billing, and report generation

Persistence

medical.json

Lightweight local JSON storage shared with the CLI version

Quick Start

1. Clone the repository

git clone <your-repo-url>
cd <your-repo-folder>


2. Install dependencies

pip install streamlit


3. Launch MEDX

streamlit run medical_app.py


Open the local URL shown in your terminal (usually http://localhost:8501). If medical.json is empty, click Load Sample Pharmacy Data in the sidebar to populate demo batches and customers.

Project Structure

.
├── medical_app.py          # MEDX Streamlit web console & 3D cursor stage
├── medical.json            # Auto-created local JSON database for medicines & customers
├── customer_<phone>.txt    # Generated customer purchase reports (on export)
└── README.md               # Project documentation


Data Schema (medical.json)

{
  "medicines": [
     {
      "id": "MED-A1B2",
      "name": "Paracetamol 500mg Tablet",
      "batch": "PCM-201",
      "quantity": 120,
      "mrp": 32.0,
      "expiry": "2027-11-18",
      "added_on": "2026-12-13 14:30:00"
    }
  ],
  "customers": [
    {
      "id": "CUS-X9Y8",
      "name": "Aarav Sharma",
      "phone": "9876543210",
      "purchases": [
        {
          "medicine": "Paracetamol 500mg Tablet",
          "batch": "PCM-201",
          "quantity": 2,
          "MRP": 32.0,
          "Paid": 64.0,
          "date": "2026-12-13 14:45:00"
        }
      ]
    }
  ]
}
