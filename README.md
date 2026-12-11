# Occasio - Occasion Based Product Recommendation System

Occasio is an occasion-based product recommendation application that helps users discover relevant products for special moments such as birthdays, weddings, Diwali, Valentine's Day, anniversaries, and office parties.

Users enter an occasion, and the system analyzes the available product catalog to return ranked recommendations through a responsive React interface.

## Features

- **Occasion-based search:** Search using a free-text occasion or select a suggested occasion.
- **Hybrid recommendation engine:** Combines TF-IDF, cosine similarity, and occasion-specific keyword matching.
- **Ranked recommendations:** Products are returned in descending order of relevance.
- **Product information:** Displays product title, category, description, and available product images.
- **Product filtering:** Only active and approved products are included in the recommendation catalog.
- **Responsive interface:** Search and recommendation results are displayed on the same page.
- **Loading and empty states:** Provides feedback while searching and when no relevant products are found.
- **REST API:** FastAPI endpoints for health checks, supported occasions, and recommendations.


## Screenshots

### 1. Occasio Landing Page

Users can enter an occasion or select a suggested occasion to discover relevant products.

![Occasio Landing Page](screenshots/occasion-input.png)

### 2. Product Recommendations

Occasio displays ranked product recommendations based on the selected occasion, including product images, categories, descriptions, and relevance scores.

![Occasio Recommendation Results](screenshots/recommendation-results.png)


## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Frontend tooling | Vite |
| Backend | Python, FastAPI |
| Data validation | Pydantic |
| Recommendation engine | Scikit-learn |
| Text representation | TF-IDF |
| Similarity calculation | Cosine similarity |
| Testing | Pytest, FastAPI TestClient |
| API server | Uvicorn |
| Data source | JSON product catalog |

## Project Structure

```text
occasio/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   └── data/
│   │       └── products.json
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── .env.example
│   └── package.json
│
├── screenshots/
├── .gitignore
└── README.md
```

## How the Recommendation Engine Works

Occasio uses a hybrid content-based recommendation approach.

Instead of relying on an external LLM or a hosted vector database, the application analyzes product text locally using Scikit-learn.

### 1. Product Catalog Processing

The backend loads products from the JSON catalog and filters out products that are not active or approved.

The catalog service normalizes relevant product fields into a consistent internal structure, including:

- Product ID
- Product title
- Category
- Description
- Image URL
- Searchable text

Category information is inferred from available product information where the source data does not provide a directly usable category field.

### 2. TF-IDF Vectorization

TF-IDF (Term Frequency-Inverse Document Frequency) converts product text into numerical feature vectors.

This helps the system identify words that are useful for distinguishing products.

### 3. Cosine Similarity

The user's occasion is compared with product text using cosine similarity.

A higher similarity score indicates a stronger textual relationship between the occasion and the product.

### 4. Occasion-Specific Keyword Matching

The system maintains keyword profiles for supported occasions.

For example, a Diwali search can consider terms such as:

- Diwali
- Deepavali
- Diyas
- Dry fruits
- Gift hampers
- Festive gifts

These occasion-specific terms provide additional relevance signals beyond general text similarity.

### 5. Hybrid Scoring

The recommendation engine combines similarity and keyword matching:

```text
Base Score =
    0.65 × TF-IDF Similarity
  + 0.35 × Keyword Match Score
```

An additional relevance boost is applied when a product explicitly matches the requested occasion. The final score is capped at 1.0.

### 6. Diversity and Ranking

The engine applies diversity penalties to reduce repetitive recommendations, including repeated categories and highly similar product titles.

The final recommendations are sorted by relevance score in descending order.

## Supported Occasions

The application currently supports the following 15 occasion profiles:

1. Birthday
2. Wedding
3. Diwali
4. Valentine's Day
5. Office Party
6. Anniversary
7. Housewarming
8. Christmas
9. Mother's Day
10. Father's Day
11. Raksha Bandhan
12. Graduation
13. Baby Shower
14. Eid
15. Holi

Users can also enter custom occasions. Results depend on whether the product catalog contains relevant matching terms.

## Getting Started

### Prerequisites

Install the following:

- Python 3.11 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd occasio
```

Replace the placeholder with your actual public GitHub repository URL.

### 2. Set Up the Backend

Open a terminal:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Set Up the Frontend

Open a second terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the React development server:

```powershell
npm run dev
```

Open the local URL printed by Vite, usually:

```text
http://localhost:5173
```

The frontend communicates with the backend using the configured API base URL.

By default, it uses:

```text
http://127.0.0.1:8000/api/v1
```

To override this, create a `.env` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

## API Documentation

All API endpoints use the `/api/v1` prefix.

### 1. Health Check

**Endpoint**

```http
GET /api/v1/health
```

**Example response**

```json
{
  "status": "healthy",
  "service": "Occasio API"
}
```

### 2. Get Supported Occasions

**Endpoint**

```http
GET /api/v1/occasions/
```

**Example response**

```json
{
  "occasions": [
    "Birthday",
    "Wedding",
    "Diwali",
    "Valentine's Day",
    "Office Party"
  ]
}
```

The actual response contains all 15 supported occasions.

### 3. Get Product Recommendations

**Endpoint**

```http
POST /api/v1/recommendations/
```

**Request body**

```json
{
  "occasion": "Diwali",
  "limit": 5
}
```

**Example response structure**

```json
{
  "occasion": "Diwali",
  "total": 2,
  "recommendations": [
    {
      "product_id": "product-id",
      "title": "Diwali Gift Hamper",
      "category": "Gift Hampers",
      "description": "A festive gift hamper.",
      "image_url": "https://example.com/image.png",
      "score": 0.76
    }
  ]
}
```

The example illustrates the response structure. Actual products, descriptions, image URLs, and scores depend on the supplied catalog.

**Request validation**

- Occasion is required.
- Occasion must contain between 1 and 100 characters.
- Recommendation limit defaults to 10.
- Recommendation limit must be between 1 and 50.

Invalid requests return HTTP 422.

## Running Tests

The backend includes automated tests for the product catalog, recommendation engine, and API endpoints.

From the backend directory, activate the virtual environment and run:

```powershell
python -m pytest -v
```

Current test results:

| Test Area | Passed |
|---|---:|
| API endpoints | 6 |
| Product catalog | 5 |
| Recommendation engine | 7 |
| **Total** | **18** |

All 18 backend tests passed during development.

### Frontend Quality Checks

From the frontend directory:

```bash
npm run lint
```

Build the production frontend:

```bash
npm run build
```

Both checks passed during development.

## Design Decisions

### Why FastAPI?

FastAPI provides a lightweight Python API framework with request validation, automatic API documentation, and straightforward integration with Scikit-learn.

### Why React?

React makes it easier to build reusable UI components and manage search, loading, error, and recommendation states.

### Why TF-IDF and Cosine Similarity?

The supplied catalog is relatively small. TF-IDF and cosine similarity provide a simple, explainable, and locally executable recommendation approach without requiring an external embedding service or vector database.

### Why a Hybrid Approach?

TF-IDF captures textual similarity, while occasion-specific keyword profiles add domain knowledge. Combining both helps the system recognize occasion-related product terms that generic text similarity might not adequately prioritize.

### Why No Database or Vector Database?

The current assignment uses a local JSON catalog. For this dataset size and scope, loading and indexing the catalog locally keeps the architecture simple and avoids unnecessary infrastructure.

A vector database or semantic embedding model could be considered if the catalog grows significantly or more advanced semantic retrieval becomes necessary.

## Open-Source Tools and References

This project uses the following open-source tools and libraries:

- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Vite](https://vite.dev/guide/)
- [Scikit-learn](https://scikit-learn.org/stable/)
- [Pydantic](https://docs.pydantic.dev/latest/)
- [Pytest](https://docs.pytest.org/en/stable/)
- [Uvicorn](https://www.uvicorn.org/)

Please refer to each project's official documentation and license for details.

## AI Assistance Disclosure

AI coding assistants, including ChatGPT and GitHub Copilot, were used during development.

ChatGPT: Used for implementation guidance, architecture discussions, debugging support, test planning, code review, and documentation preparation.

GitHub Copilot: Used for coding assistance, identifying potential bugs, suggesting fixes, and helping develop test cases.

AI-generated suggestions were reviewed, adapted, and tested during implementation. The final application was run and verified in the development environment, including all 18 passing backend tests and successful frontend lint and production build checks.

AI tools were used as development assistants, not as substitutes for understanding and validating the implementation.

## Future Improvements

- Semantic search using sentence embeddings.
- Vector search for larger product catalogs.
- More advanced category-aware ranking.
- User preference and personalization support.
- Recommendation feedback and evaluation metrics.
- Deployment with a hosted backend and frontend.

## Author

Developed Occasio an Occasion Based Product Recommendation System by Jitendra Dewangan.
