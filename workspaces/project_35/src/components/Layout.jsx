import React from 'react';
import GlobalStyles from '../styles/GlobalStyles';

/**
 * Layout component handles the overall structure and global styles for the application.
 */
const Layout = ({ children }) => {
  return (
    <> 
      <GlobalStyles />
      <div className="main-layout">
        {/* Assuming header/nav components would go here */}
        <main className="content-wrapper">
          <div className="container">
            {children}
          </div>
        </main>
        {/* Assuming footer component would go here */}
      </div>
    </> 
  );
};

export default Layout;
