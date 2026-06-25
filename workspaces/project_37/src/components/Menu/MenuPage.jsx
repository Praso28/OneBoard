import React from 'react';
import '../styles/main.css'; // Ensure access to global styles

const MenuPage = () => {
  // Helper component for a menu section
  const MenuSection = ({ title, id, children }) => (
    <section id={id} className={`menu-section container bg-secondary`}>
      <h2 className={`text-primary`}>{title}</h2>
      <div className="menu-grid">
        {children}
      </div>
    </section>
  );

  return (
    <div className="menu-page-wrapper">
      <div className="container">
        <h1 className="text-primary menu-main-title">Our Delicious Offerings</h1>
        
        {/* 1. Hot Drinks Section */}
        <MenuSection title="☕ Hot Drinks" id="hot-drinks">
          {/* Placeholder Cards for Hot Drinks */}
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍵</div>
            <h3 className="text-primary">Espresso Latte</h3>
            <p>A rich blend of espresso and steamed milk.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">☕</div>
            <h3 className="text-primary">Cappuccino</h3>
            <p>Perfectly textured foam over smooth coffee.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍃</div>
            <h3 className="text-primary">Chai Tea</h3>
            <p>Spiced black tea, comforting and warm.</p>
          </div>
        </MenuSection>

        {/* 2. Cold Drinks Section */}
        <MenuSection title="🧊 Cold Drinks" id="cold-drinks">
          {/* Placeholder Cards for Cold Drinks */}
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍓</div>
            <h3 className="text-primary">Strawberry Smoothie</h3>
            <p>Fresh blended strawberries and yogurt.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍋</div>
            <h3 className="text-primary">Lemonade Refresher</h3>
            <p>Tangy and sweet, perfect for summer.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🥥</div>
            <h3 className="text-primary">Coconut Cooler</h3>
            <p>Tropical flavor blend, chilled to perfection.</p>
          </div>
        </MenuSection>

        {/* 3. Bakery Section */}
        <MenuSection title="🥐 Bakery Goods" id="bakery">
          {/* Placeholder Cards for Bakery Goods */}
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍩</div>
            <h3 className="text-primary">Chocolate Donut</h3>
            <p>Glazed and dunked in rich chocolate.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🍪</div>
            <h3 className="text-primary">Oatmeal Cookies</h3>
            <p>Classic, chewy, and satisfying.</p>
          </div>
          <div className="menu-card placeholder-card" style={{ minHeight: '150px' }}>
            <div className="card-icon">🥐</div>
            <h3 className="text-primary">Croissant</h3>
            <p>Flaky, buttery goodness at its peak.</p>
          </div>
        </MenuSection>

      </div>
    </div>
  );
};

export default MenuPage;
