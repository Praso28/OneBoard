import React, { useState } from 'react';
import '../styles/main.css';

/**
 * Placeholder data for coffee items.
 * In a real application, this would come from an API call.
 * @type {Array<{name: string, icon: string, description: string, price: number}>}
 */
const coffeeItems = [
  {
    name: "Espresso Latte",
    icon: "☕",
    description: "A rich blend of espresso and steamed milk, perfected for a smooth start.",
    price: 4.50,
  },
  {
    name: "Iced Caramel Macchiato",
    icon: "🧊",
    description: "Layers of espresso, creamy milk, and sweet caramel drizzle. Chilled bliss.",
    price: 5.25,
  },
  {
    name: "Vanilla Bean Cappuccino",
    icon: "🍃",
    description: "Classic cappuccino elevated with fragrant vanilla bean notes and perfect foam.",
    price: 4.75,
  },
  {
    name: "Seasonal Berry Smoothie",
    icon: "🍓",
    description: "Fresh blended local berries, yogurt, and a hint of lemon zest. Healthy and vibrant.",
    price: 6.00,
  },
  {
    name: "Spiced Chai Tea",
    icon: "🍂",
    description: "A warming mix of aromatic spices (cardamom, cinnamon) steeped in black tea.",
    price: 4.00,
  },
];

/**
 * Interactive Card Component for displaying menu items.
 * Handles hover effects and expanding descriptions.
 * @param {object} props.item - The menu item object.
 */
const MenuItemCard = ({ item }) => {
  // State to manage whether the description is expanded or collapsed
  const [isExpanded, setIsExpanded] = useState(false);

  // Determine card classes and styles based on state
  const cardClassName = "menu-card item-card";

  return (
    <div className={cardClassName} role="article">
      {/* Visible Header Area */}
      <div className="item-header">
        <div className="card-icon">{item.icon}</div>
        <h3 className="text-primary item-name">{item.name}</h3>
        <div className="item-price">${item.price.toFixed(2)}</div>
      </div>

      {/* Description Toggle Area */}
      <div className="item-description-container">
        <button
          className="description-toggle-btn"
          onClick={() => setIsExpanded(!isExpanded)}
          aria-expanded={isExpanded}
          aria-controls={`description-${item.name.replace(/[^a-zA-Z0-9]/g, '')}`}
        >
          {isExpanded ? 'Hide Details ▲' : 'View Details ▼'}
        </button>
      </div>

      {/* Collapsible Description Content */}
      <div
        id={`description-${item.name.replace(/[^a-zA-Z0-9]/g, '')}`}
        className={`item-description ${isExpanded ? 'active' : ''}`}
        aria-hidden={!isExpanded}
      >
        <p>{item.description}</p>
      </div>
    </div>
  );
};

/**
 * Wrapper Component to display all menu items.
 * This simulates the structure used in MenuPage.jsx.
 */
const MenuItemsDisplay = () => {
    return (
        <div className="menu-items-grid">
            {coffeeItems.map((item, index) => (
                <MenuItemCard key={index} item={item} />
            ))}
        </div>
    );
};

export default MenuItemsDisplay;