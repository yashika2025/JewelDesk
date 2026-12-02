
import { useState, useEffect } from "react";
import { getProducts, addToCart } from "./services/api";
import {
  Search,
  ShoppingBag,
  Menu,
  X,
  ArrowRight,
  ChevronDown,
  Heart,
  Sparkles,
  MapPin,
  Phone,
} from "lucide-react";
import "./App.css";

const collections = [
  {
    name: "Gold Jewellery",
    subtitle: "Timeless elegance",
    image:
      "https://images.unsplash.com/photo-1611652022419-a9419f74343d?w=700",
  },
  {
    name: "Earrings",
    subtitle: "Made to be noticed",
    image:
      "https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=700",
  },
  {
    name: "Necklaces",
    subtitle: "Elegance in every detail",
    image:
      "https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f?w=700",
  },
  {
    name: "Rings",
    subtitle: "A little extra sparkle",
    image:
      "https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=700",
  },
];



function App() {
  const [menuOpen, setMenuOpen] = useState(false);
    const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [addingProductId, setAddingProductId] = useState(null);
const [cartMessage, setCartMessage] = useState("");

  useEffect(() => {
    getProducts()
      .then((data) => {
        setProducts(data.results || []);
      })
      .catch((err) => {
        console.error("Product loading error:", err);
        setError("Unable to load products. Please try again later.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const handleAddToBag = async (productId) => {
  try {
    setAddingProductId(productId);
    setCartMessage("");

    const data = await addToCart(productId, 1);

    setCartMessage(data.message || "Added to your bag!");
  } catch (error) {
    setCartMessage(error.message || "Unable to add this product.");
  } finally {
    setAddingProductId(null);
  }
};
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchText, setSearchText] = useState("");
  const [bagCount] = useState(0);

  return (
    <div className="site-wrapper">
      <div className="announcement">
        <Sparkles size={13} />
        <span>Timeless jewellery. Beautifully yours.</span>
        <Sparkles size={13} />
      </div>

      <header className="navbar">
        <button
          className="mobile-menu-icon"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle menu"
        >
          {menuOpen ? <X /> : <Menu />}
        </button>

        <a href="#home" className="brand">
          <span className="brand-name">NAV DURGA</span>
          <span className="brand-subtitle">JEWELLERS</span>
        </a>

        <nav className={`nav-links ${menuOpen ? "nav-open" : ""}`}>
          <a href="#home" onClick={() => setMenuOpen(false)}>Home</a>
          <a href="#collections" onClick={() => setMenuOpen(false)}>Collections</a>
          <a href="#featured" onClick={() => setMenuOpen(false)}>Our Jewellery</a>
          <a href="#about" onClick={() => setMenuOpen(false)}>Our Story</a>
          <a href="#contact" onClick={() => setMenuOpen(false)}>Contact</a>
        </nav>

        <div className="nav-actions">
          <button
            aria-label="Search"
            onClick={() => setSearchOpen(!searchOpen)}
          >
            <Search />
          </button>
          <a href="#shopping-bag" className="bag-link" aria-label="Shopping bag">
            <ShoppingBag />
            <span className="bag-count">{bagCount}</span>
          </a>
        </div>
      </header>

      {searchOpen && (
        <div className="search-panel">
          <Search size={19} />
          <input
            autoFocus
            placeholder="Search jewellery..."
            value={searchText}
            onChange={(event) => setSearchText(event.target.value)}
          />
          <button onClick={() => setSearchOpen(false)} aria-label="Close search">
            <X />
          </button>
        </div>
      )}

      <main>
        <section className="hero-section" id="home">
          <div className="hero-content">
            <span className="eyebrow">THE ART OF FINE JEWELLERY</span>
            <h1>
              Jewellery that
              <br />
              tells <em>your story.</em>
            </h1>
            <p>
              Discover thoughtfully chosen pieces that celebrate
              life's most beautiful moments.
            </p>
            <a href="#collections" className="primary-button">
              EXPLORE COLLECTION <ArrowRight size={17} />
            </a>
            <div className="hero-note">
              <span className="note-line" />
              <span>CRAFTED FOR YOUR SPECIAL MOMENTS</span>
            </div>
          </div>

          <div className="hero-image">
            <img
              src="https://images.unsplash.com/photo-1611652022419-a9419f74343d?w=1400"
              alt="Elegant gold jewellery"
            />
            <div className="hero-image-label">
              <span>THE SIGNATURE COLLECTION</span>
              <span>Elegance beyond time</span>
            </div>
          </div>
          <div className="hero-decoration">ND</div>
        </section>

        <section className="trust-strip">
          <div><Sparkles /><span>TIMELESS DESIGNS</span></div>
          <div><Heart /><span>PIECES TO TREASURE</span></div>
          <div><MapPin /><span>VISIT OUR STORE</span></div>
        </section>

        <section className="collections-section" id="collections">
          <div className="section-heading">
            <span className="eyebrow">EXPLORE OUR WORLD</span>
            <h2>Find your <em>forever piece.</em></h2>
            <p>Discover jewellery for every mood, moment and memory.</p>
          </div>

          <div className="collection-grid">
            {collections.map((item) => (
              <a href="#featured" className="collection-card" key={item.name}>
                <div className="collection-image">
                  <img src={item.image} alt={item.name} />
                  <span className="collection-arrow"><ArrowRight /></span>
                </div>
                <div className="collection-info">
                  <div>
                    <h3>{item.name}</h3>
                    <p>{item.subtitle}</p>
                  </div>
                  <ArrowRight size={18} />
                </div>
              </a>
            ))}
          </div>
        </section>

        <section className="featured-section" id="featured">
          <div className="featured-heading">
            <div>
              <span className="eyebrow">A FEW OF OUR FAVOURITES</span>
              <h2>Featured <em>treasures.</em></h2>
            </div>
            <a href="#collections" className="text-link">
              EXPLORE ALL <ArrowRight size={16} />
            </a>
          </div>

          
<div className="product-grid">
  {loading && <p>Loading our jewellery collection...</p>}

  {error && <p>{error}</p>}

  {!loading && !error && products.length === 0 && (
    <p>No products available at the moment.</p>
  )}
  
  {cartMessage && <p className="cart-message">{cartMessage}</p>}
  {products.map((product) => (
    <article className="product-card" key={product.id}>
      <div className="product-image">
        <img
          src={product.main_image || "https://placehold.co/600x600?text=Jewellery"}
          alt={product.name}
        />

        {product.is_new_arrival && (
          <span className="product-tag">NEW ARRIVAL</span>
        )}

        <button className="wishlist-button" aria-label="Save product">
          <Heart size={18} />
        </button>
      </div>

      <div className="product-info">
        <span>{product.category?.name || product.material}</span>
        <h3>{product.name}</h3>
        <p>₹{Number(product.price).toLocaleString("en-IN")}</p>
        <p>{product.purity} · {product.weight} g</p>
        <button
  className="add-to-bag-button"
  onClick={() => handleAddToBag(product.id)}
  disabled={addingProductId === product.id}
>
  {addingProductId === product.id ? "ADDING..." : "ADD TO BAG"}
</button>
      </div>
    </article>
  ))}
</div>

        </section>

        <section className="story-section" id="about">
          <div className="story-image">
            <img
              src="https://images.unsplash.com/photo-1617038220319-276d3cfab638?w=1000"
              alt="Jewellery craftsmanship"
            />
          </div>
          <div className="story-content">
            <span className="eyebrow">A LEGACY OF BEAUTY</span>
            <h2>More than jewellery. <em>A feeling.</em></h2>
            <p>
              At Nav Durga Jewellers, every piece is an opportunity
              to celebrate individuality, tradition and the moments
              that stay with you forever.
            </p>
            <a href="#contact" className="primary-button">
              GET IN TOUCH <ArrowRight size={17} />
            </a>
          </div>
        </section>

        <section className="visit-section" id="contact">
          <span className="eyebrow">WE WOULD LOVE TO MEET YOU</span>
          <h2>Your next favourite piece <em>awaits.</em></h2>
          <p>Visit our store or contact us to know more about our collections.</p>
          <div className="visit-actions">
            <a href="tel:" className="primary-button">
              <Phone size={16} /> CONTACT US
            </a>
            <a href="#home" className="secondary-button">
              BACK TO TOP <ChevronDown size={16} />
            </a>
          </div>
        </section>
      </main>

      <footer className="footer">
        <a href="#home" className="brand footer-brand">
          <span className="brand-name">NAV DURGA</span>
          <span className="brand-subtitle">JEWELLERS</span>
        </a>
        <p>Timeless jewellery for every beautiful story.</p>
        <span className="footer-copy">© {new Date().getFullYear()} Nav Durga Jewellers</span>
      </footer>
    </div>
  );
}

export default App;
