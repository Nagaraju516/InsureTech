import React from 'react';
import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
            <strong style={{ color: '#fff' }}>InsureTech – Intelligent Insurance Management Platform</strong>
            <span className="badge badge-teal">100% Local · No API Keys</span>
          </div>
          <p style={{ margin: '6px 0 0', maxWidth: 580 }}>
            100% local full-stack insurance platform with illustrative premium formulas, cash-free simulated payments,
            and advisory local AI/ML risk &amp; fraud analysis. Zero external paid APIs.
          </p>
        </div>
        <nav aria-label="Footer Navigation" style={{ display: 'flex', gap: 18, alignItems: 'center', flexWrap: 'wrap' }}>
          <Link to="/about">About</Link>
          <Link to="/categories">Categories</Link>
          <Link to="/policies">Policies</Link>
          <Link to="/calculator">Premium Calculator</Link>
        </nav>
      </div>
    </footer>
  );
}
