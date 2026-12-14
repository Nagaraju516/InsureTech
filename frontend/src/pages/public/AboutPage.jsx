import React from 'react';
import { PublicLayout } from '../../components/Layout';

export default function AboutPage() {
  return (
    <PublicLayout>
      <div className="container" style={{ padding: '40px 20px' }}>
        <div className="card" style={{ marginBottom: 20 }}>
          <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>About InsureTech</h1>
          <p style={{ color: 'var(--slate-700)' }}>
            <strong>InsureTech – Intelligent Insurance Management Platform</strong> is a self-contained, local-first
            full-stack web platform built with React, Django REST Framework, MySQL/SQLite, and local Python AI/ML.
          </p>
          <div className="grid-3" style={{ marginTop: 20 }}>
            <div className="kpi-card">
              <div className="kpi-label">External API Keys</div>
              <div className="kpi-value">0</div>
              <p style={{ fontSize: '0.86rem', color: 'var(--slate-600)', marginBottom: 0 }}>
                Zero paid APIs, external AI keys, or third-party payment gateways.
              </p>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Insurance Lines</div>
              <div className="kpi-value">4 Categories</div>
              <p style={{ fontSize: '0.86rem', color: 'var(--slate-600)', marginBottom: 0 }}>
                Health, Life, Vehicle, and Property with bespoke eligibility &amp; calculators.
              </p>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">AI Governance</div>
              <div className="kpi-value">Advisory Only</div>
              <p style={{ fontSize: '0.86rem', color: 'var(--slate-600)', marginBottom: 0 }}>
                Human administrators hold exclusive authority for claim approvals and rejections.
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Demonstration &amp; Illustrative Disclaimers</h2>
          <ul style={{ color: 'var(--slate-700)', display: 'grid', gap: 8 }}>
            <li>
              <strong>Illustrative Premium Formulas:</strong> Base rates, risk loadings, discounts, and sample tax
              calculations are transparent educational demonstrations, not binding insurer quotes.
            </li>
            <li>
              <strong>Simulated Payments:</strong> All checkout flows are cash-free simulations supporting both
              success and failure testing without collecting real bank or card numbers.
            </li>
            <li>
              <strong>Local Password Reset Demo:</strong> Password reset tokens are generated and validated locally
              without external SMTP services.
            </li>
          </ul>
        </div>
      </div>
    </PublicLayout>
  );
}
