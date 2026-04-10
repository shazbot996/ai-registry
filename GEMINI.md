# AI Solutions Registry - GEMINI Context

This document provides essential context for the AI assistant to understand the "AI Solutions Registry" project.

## 1. Project Overview

The AI Solutions Registry is a Django-based web application designed for a corporate governance board. Its primary purpose is to create and manage a centralized database of all software applications within the organization that have AI capabilities.

The project aims to combat "AI sprawl" by providing a clear, comprehensive, and verifiable view of the company's AI portfolio.

## 2. Key Goals

-   **Centralize Information:** Build a single source of truth for all AI-powered tools and features in use.
-   **Assess Risk & Overlap:** Enable the governance board to understand the risk profile of the AI portfolio, identify redundant capabilities, and find opportunities for consolidation.
-   **Govern New AI Adoption:** Create a "decisioning engine" to help the board manage and approve requests for new AI products and licenses.
-   **Improve Efficiency:** Reduce wasted spending on redundant tools and streamline the AI adoption process.
-   **Crowdsource & Verify:** Allow users to submit information about AI capabilities and have a formal council verify that information for accuracy.

## 3. Core Concepts & Terminology

-   **Application:** A software product the company uses (e.g., Microsoft Office, Salesforce).
-   **Vendor:** The company that provides the Application (e.g., Microsoft).
-   **AI Capability:** The core entity. This is a *specific AI-powered feature* within an Application (e.g., "Meeting Summary" in Zoom, "Copilot" in Word).
-   **AI Model:** The underlying model that powers a capability (e.g., GPT-4, Claude 3.5 Sonnet).
-   **Business Unit:** An internal department that uses these applications (e.g., Marketing, HR).
-   **Capability Usage:** A record linking a Business Unit to an AI Capability, describing their specific use case and risk assessment.
-   **Decision Agent:** An AI-powered chatbot that can query the registry's database to provide insights, answer questions, and help the governance board make informed decisions.

## 4. Project Structure

The project is a standard Django application with a clear separation of concerns.

-   `/config/`: This is the main Django project directory.
    -   `settings.py`: Contains all project settings, including database configuration, installed apps, and environment variable loading.
    -   `urls.py`: The root URL configuration for the entire project.
-   `/registry/`: This is the primary Django app containing the core application logic.
    -   `models.py`: **The most important file for data structure.** Defines all the database tables (Application, AICapability, Vendor, etc.).
    -   `views.py`: Contains the logic for handling web requests and rendering pages (e.g., the main dashboard, edit forms).
    -   `urls.py`: URL routing for the `registry` app.
    -   `forms.py`: Defines the forms used for creating and editing data (e.g., `ApplicationForm`).
    -   `admin.py`: Configuration for the Django admin interface.
    -   `services/ai_agent.py`: Contains the logic for the "Decision Agent," which interacts with Google's Vertex AI (Gemini models).
    -   `templates/registry/`: Contains the Django HTML templates for the user interface.
-   `/manage.py`: The standard Django command-line utility.
-   `requirements.txt`: Lists the Python package dependencies for the project.

## 5. Key Files Quick Reference

-   **Data Schema:** `registry/models.py`
-   **Main Views/Pages:** `registry/views.py`
-   **AI Chatbot Logic:** `registry/services/ai_agent.py`
-   **URL Structure:** `config/urls.py` and `registry/urls.py`
-   **Project Settings:** `config/settings.py`
-   **Frontend Templates:** `registry/templates/registry/`

## 6. Development Workflow

-   **Setup:** The project uses a Python virtual environment (`.venv/`) and manages dependencies via `pip` and `requirements.txt`. Environment variables are loaded from a `.env` file for local development.
-   **Running the Server:** The standard `python manage.py runserver` command is used to start the development server.
-   **Database Migrations:** Changes to `registry/models.py` require running `python manage.py makemigrations` and `python manage.py migrate`.
-   **Running Tests:** The project has a `registry/tests.py` file. Tests are run using `python manage.py test`.
-   **AI Integration:** The AI Decision Agent relies on environment variables for Google Cloud (`GCP_PROJECT_ID`, `PREFERRED_GEMINI_MODEL`, etc.) and connects to Vertex AI.
-   **Schema Changes & Seed Data:** The project uses a seed data file at `registry/fixtures/seed_data.json` to populate the database with initial data. **Crucially, whenever a change is made to `registry/models.py`, this seed data file MUST be updated to reflect the new schema.** The `rebuild.sh` script, which runs migrations and then loads this data via the `seed_data` management command, should be used to ensure a clean and populated database.
