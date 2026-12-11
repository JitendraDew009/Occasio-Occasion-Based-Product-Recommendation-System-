
function ProductCard({ product }) {
  const description =
    product.description || "A thoughtful gift for your special occasion.";

  return (
    <article className="product-card">
      <div className="product-image-wrapper">
        {product.image_url ? (
          <img
            src={product.image_url}
            alt={product.title}
            className="product-image"
            loading="lazy"
          />
        ) : (
          <div className="product-image-placeholder">
            <span>✦</span>
            <p>Image coming soon</p>
          </div>
        )}

        {product.category && (
          <span className="product-category">
            {product.category}
          </span>
        )}
      </div>

      <div className="product-details">
        <h3 className="product-title">{product.title}</h3>

        <p className="product-description">
          {description.length > 110
            ? `${description.slice(0, 110)}...`
            : description}
        </p>

        <div className="product-footer">
          <span className="relevance-label">
            Recommended for you
          </span>

          <span className="relevance-score">
            {Math.round(product.score * 100)}% match
          </span>
        </div>
      </div>
    </article>
  );
}

export default ProductCard;
