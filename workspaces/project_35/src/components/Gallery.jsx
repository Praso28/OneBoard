import React, { useState } from 'react';
import '../styles/Gallery.module.css'; // Assuming a module CSS file for styling

// Mock image data structure
// In a real application, this would likely come from a data source or API
const galleryImages = [
  { id: 1, src: 'images/image1.jpg', alt: 'Description of the first beautiful landscape' },
  { id: 2, src: 'images/image2.jpg', alt: 'Close-up shot of vibrant flowers in the garden' },
  { id: 3, src: 'images/image3.jpg', alt: 'View of the modern cityscape at sunset' },
  { id: 4, src: 'images/image4.jpg', alt: 'Group portrait of friends laughing outdoors' },
];

/**
 * Lightbox Modal Component
 * Handles the display of the full-size image.
 */
const Lightbox = ({ imageSrc, alt, onClose }) => {
  if (!imageSrc) return null;

  return (
    <div className="lightbox-overlay" onClick={onClose}>
      <div className="lightbox-content" onClick={(e) => e.stopPropagation()}> 
        <button className="lightbox-close" onClick={onClose}>&times;</button>
        <img src={imageSrc} alt={alt} className="lightbox-image" />
      </div>
    </div>
  );
};

/**
 * Gallery Component
 * Displays thumbnails and handles lightbox interaction.
 */
const Gallery = () => {
  const [selectedImage, setSelectedImage] = useState(null); // { src: string, alt: string }

  const openLightbox = (image) => {
    setSelectedImage(image);
  };

  const closeLightbox = () => {
    setSelectedImage(null);
  };

  return (
    <section className="gallery-section">
      <h2>Our Portfolio Gallery</h2>
      
      <div className="thumbnail-grid">
        {galleryImages.map((image) => (
          <div key={image.id} className="thumbnail-container" onClick={() => openLightbox(image)}>
            <img
              src={image.src} // Thumbnail source
              alt={image.alt}
              className="thumbnail-image"
              loading="lazy"
              // Note: For local development, ensure the 'images/' directory structure exists.
            />
          </div>
        ))}
      </div>

      {/* The Modal/Lightbox Display */}
      <Lightbox 
        imageSrc={selectedImage ? selectedImage.src : null}
        alt={selectedImage ? selectedImage.alt : ''}
        onClose={closeLightbox}
      />
    </section>
  );
};

export default Gallery;
