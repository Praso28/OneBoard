import { createGlobalStyle } from 'styled-components';

const GlobalStyles = createGlobalStyle`
  /* 1. CSS Reset & Box Sizing */
  *, *::before, *::after {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    /* Use system fonts for better fallback */
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  }

  /* 2. Base Typography */
  body {
    line-height: 1.6;
    color: var(--color-text-primary);
    background-color: var(--color-background-primary);
    /* Ensure the body takes up at least the full viewport height */
    min-height: 100vh;
    padding: 20px; /* Add some breathing room globally */
  }

  /* 3. Utility & Structure */
  .container {
    max-width: 1200px; /* Standard content width */
    margin: 0 auto;
    padding: 0 20px;
  }

  /* 4. Global Utility Classes (If needed, though components are preferred) */
  .text-center & {
    text-align: center;
  }
  
  /* 5. Accessibility Enhancements */
  a { 
    color: var(--color-primary); 
    text-decoration: none; 
    transition: color 0.2s ease-in-out; 
  }
  a:hover {
    text-decoration: underline;
    color: var(--color-primary-dark); /* A slight darken on hover */
  }
`;