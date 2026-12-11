
import { useEffect, useState } from "react";

import OccasionSearch from "./components/OccasionSearch";
import OccasionChips from "./components/OccasionChips";
import ProductGrid from "./components/ProductGrid";
import LoadingState from "./components/LoadingState";
import EmptyState from "./components/EmptyState";

import {
  fetchOccasions,
  fetchRecommendations,
} from "./services/api";

function App() {
  const [occasions, setOccasions] = useState([]);
  const [selectedOccasion, setSelectedOccasion] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [searchedOccasion, setSearchedOccasion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [hasSearched, setHasSearched] = useState(false);

  useEffect(() => {
    async function loadOccasions() {
      try {
        const data = await fetchOccasions();
        setOccasions(data.occasions || []);
      } catch (err) {
        setError("Unable to load occasion suggestions.");
      }
    }

    loadOccasions();
  }, []);

  async function handleSearch(occasion) {
    setSelectedOccasion(occasion);
    setSearchedOccasion(occasion);
    setIsLoading(true);
    setError("");
    setRecommendations([]);
    setHasSearched(true);

    try {
      const data = await fetchRecommendations(occasion, 10);
      setRecommendations(data.recommendations || []);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="app">
      <header className="site-header">
        <a href="/" className="brand">
          <span className="brand-symbol">O</span>
          <span>Occasio</span>
        </a>

        <span className="header-tagline">
          Thoughtful gifts, chosen for every moment.
        </span>
      </header>

      <section className="hero">
        <div className="hero-eyebrow">
          <span>THE ART OF GIFTING</span>
        </div>

        <h1>
          Every occasion
          <br />
          deserves something <em>special.</em>
        </h1>

        <p className="hero-description">
          Tell us what you're celebrating. We'll help you discover
          gifts that make the moment unforgettable.
        </p>

        <OccasionSearch
          onSearch={handleSearch}
          isLoading={isLoading}
          initialValue={selectedOccasion}
        />

        <div className="suggestions">
          <span className="suggestions-label">TRY AN OCCASION</span>

          <OccasionChips
            occasions={occasions}
            selectedOccasion={selectedOccasion}
            onSelect={handleSearch}
          />
        </div>
      </section>

      <section className="results-section">
        {hasSearched && (
          <div className="results-heading">
            <div>
              <span className="section-eyebrow">CURATED FOR YOU</span>
              <h2>Gifts for {searchedOccasion}</h2>
            </div>

            {!isLoading && recommendations.length > 0 && (
              <span className="results-count">
                {recommendations.length} recommendations
              </span>
            )}
          </div>
        )}

        {isLoading && <LoadingState />}

        {!isLoading && error && (
          <div className="error-state" role="alert">
            <p>{error}</p>
            <button
              type="button"
              onClick={() => handleSearch(searchedOccasion)}
            >
              Try again
            </button>
          </div>
        )}

        {!isLoading && !error && hasSearched && recommendations.length > 0 && (
          <ProductGrid products={recommendations} />
        )}

        {!isLoading && !error && hasSearched && recommendations.length === 0 && (
          <EmptyState occasion={searchedOccasion} />
        )}
      </section>

      <footer className="site-footer">
        <p>Occasio - Make every moment meaningful.</p>
      </footer>
    </main>
  );
}

export default App;
