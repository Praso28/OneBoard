import React from 'react';
import '../styles/main.css';

// Dummy data for the slider slides
const slides = [
  {
    id: 1,
    title: "Fuel Your Creativity",
    subtitle: "High-quality coffee blends and artisanal pastries for every mood.",
    buttonText: "View Menu",
    buttonLink: "#menu",
    bgImage: "https://images.unsplash.com/photo-1559405057-8b77105c48ee?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=1470&q=80", // Coffee shop scene
    overlayColor: "rgba(0, 0, 0, 0.5)", // Dark overlay for readability
  },
  {
    id: 2,
    title: "Seasonal Refreshments",
    subtitle: "Celebrate summer with our limited-edition fruit and iced beverage lineup.",
    buttonText: "Explore Deals",
    buttonLink: "#contact",
    bgImage: "https://images.unsplash.com/photo-1533303821374-bc218d5d810b?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=1470&q=80", // Summer drinks scene
    overlayColor: "rgba(100, 150, 0, 0.4)", // Greenish overlay
  },
  {
    id: 3,
    title: "Perfect Pairing",
    subtitle: "Combine our premium beans with fresh, baked goods for an unmatched experience.",
    buttonText: "See Combos",
    buttonLink: "#menu",
    bgImage: "https://images.unsplash.com/photo-1534496511996-d34920855145?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=1470&q=80", // Bakery/Coffee pairing scene
    overlayColor: "rgba(0, 0, 0, 0.6)", // Dark overlay
  },
];

// Simple state management hook for simulating the slider
// In a real application, a state management solution (Redux, Context) or a dedicated hook would manage this.
const HeroSlider = () => {
  const [currentIndex, setCurrentIndex] = React.useState(0);

  // Effect/Handler to cycle through slides every 5 seconds
  React.useEffect(() => {
    const interval = setInterval(() => {
      setCurrentIndex(prevIndex => (prevIndex + 1) % slides.length);
    }, 5000);
    
    // Cleanup function
    return () => clearInterval(interval);
  }, []);

  // Calculate the current slide data
  const currentSlide = slides[currentIndex];

  return (
    <section id="home" className="hero-slider-wrapper">
      <div
        className="hero-slider-slide active-slide"
        style={{
          backgroundImage: `url('${currentSlide.bgImage}')`, 
          '--overlay-color': currentSlide.overlayColor,
        }}
      >
        {/* Overlay content for text and buttons */}
        <div className="hero-slider-overlay">
          <div className="container">
            <h1 className="text-primary hero-title">{currentSlide.title}</h1>
            <p className="hero-subtitle">{currentSlide.subtitle}</p>
            <a 
              href={currentSlide.buttonLink}
              className={`btn btn-primary hero-button`}
              aria-label={`View ${currentSlide.title.toLowerCase().replace(/\s/g, '')}`}
            >
              {currentSlide.buttonText}
            </a>
          </div>
        </div>
      </div>

      {/* Navigation Dots/Indicators */}
      <div className="hero-slider-dots">
        {[...Array(slides.length)].map((_, index) => (
          <span
            key={index}
            className={`dot ${index === currentIndex ? 'active' : ''}`}
            onClick={() => setCurrentIndex(index)}
            role="button"
            aria-label={`Go to slide ${index + 1}`}
          >
            &middot;
          </span>
        ))}
      </div>
    </section>
  );
};

export default HeroSlider;