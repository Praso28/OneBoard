import React from 'react';
import '../styles/main.css'; // Assuming main.css contains global styles

const Navigation = () => {
  const navItems = [
    { name: 'Home', link: '#home' },
    { name: 'Menu', link: '#menu' },
    { name: 'Contact', link: '#contact' },
  ];

  return (
    <header id="header" className="sticky-header">
      <div className="container header-content">
        {/* Logo/Brand */}
        <div className="logo">
          <a href="#home" className="text-primary">OneBoard</a>
        </div>

        {/* Navigation Links */}
        <nav className="nav-menu">
          <ul className="nav-list">
            {navItems.map((item) => (
              <li key={item.name}>
                <a href={item.link} className="nav-link">{item.name}</a>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  );
};

export default Navigation;
