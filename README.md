# AI Solutions Registry

The AI Solutions Registry is a web application built with Django to help corporate governance boards manage their portfolio of AI-powered software solutions. It serves as a centralized database to track AI capabilities, assess risk, and combat "AI sprawl" across the enterprise.

## Key Features

-   **Centralized Database:** Track applications, vendors, and the specific AI capabilities within them.
-   **Risk & Portfolio Management:** Assess the risk profile of the AI portfolio and identify redundant features.
-   **Governance Workflow:** A "Decision Agent" helps the board review and approve new AI solutions.
-   **Crowdsourced Information:** Allows users to submit and a council to verify information about AI capabilities.
-   **Reporting & Dashboards:** Provides an at-a-glance view of the entire AI landscape.

## Technology Stack

-   **Backend:** Python / Django
-   **Frontend:** Django Templates with HTML/CSS/JavaScript
-   **Database:** PostgreSQL
-   **AI Integration:** Google Vertex AI (Gemini)
-   **Deployment:** Configured for Google Cloud Run

## Getting Started

### Prerequisites

-   Python 3.10+
-   PostgreSQL
-   Access to a Google Cloud project with Vertex AI enabled (for the Decision Agent feature)

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd registry-project
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure environment variables:**
    Copy the `.env.example` file to `.env` and fill in the required values for your database, secret key, and Google Cloud project.
    ```bash
    cp .env.example .env
    ```

5.  **Run database migrations:**
    ```bash
    python manage.py migrate
    ```

6.  **Run the development server:**
    ```bash
    python manage.py runserver
    ```
    The application will be available at `http://127.0.0.1:8000`.

## Usage

Once the application is running, you can navigate to the home page to see the dashboard of registered AI solutions. You can add new applications, define their AI capabilities, and use the Decision Agent to ask questions about the portfolio.

## Contributing

Contributions are welcome! Please feel free to submit a pull request.
