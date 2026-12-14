import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, Calculator, Car, HeartPulse, Home, Shield, ShieldAlert, UserCheck } from 'lucide-react';
import { PublicLayout } from '../../components/Layout';
import { RatingWidget } from '../../components/RatingWidget';

const CATEGORIES = [
  {
    code: 'HEALTH',
    title: 'Health Insurance',
    desc: 'Individual & family floater plans covering hospitalization, surgery, and diagnostics.',
    icon: HeartPulse,
  },
  {
    code: 'LIFE',
    title: 'Life Insurance',
    desc: 'Term and long-horizon life protection with nominee & beneficiary management.',
    icon: UserCheck,
  },
  {
    code: 'VEHICLE',
    title: 'Vehicle Insurance',
    desc: 'Car & two-wheeler third-party and comprehensive accident coverage.',
    icon: Car,
  },
  {
    code: 'PROPERTY',
    title: 'Property Insurance',
    desc: 'Home, building, fire, and natural disaster protection for your property.',
    icon: Home,
  },
];

export default function LandingPage() {
  return (
    <PublicLayout>
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <span className="badge badge-teal" style={{ marginBottom: 14 }}>
              100% Local · Zero External API Keys · Advisory AI/ML
            </span>
            <h1 style={{ fontSize: '2.5rem', lineHeight: 1.15, margin: '0 0 16px' }}>
              Intelligent Insurance Management, Built for Clarity &amp; Trust.
            </h1>
            <p style={{ color: 'rgba(255,255,255,0.84)', fontSize: '1.05rem', marginBottom: 24 }}>
              Explore Health, Life, Vehicle, and Property policies, compute transparent illustrative premiums,
              complete cash-free simulated payments, and track claims supported by local AI risk &amp; fraud triage.
            </p>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              <Link to="/policies" className="btn btn-teal">
                Explore Insurance Plans
              </Link>
              <Link to="/calculator" className="btn btn-outline">
                <Calculator size={17} />
                Premium Calculator
              </Link>
            </div>
          </div>

          <div className="card" style={{ background: 'rgba(255,255,255,0.08)', borderColor: 'rgba(255,255,255,0.18)', color: '#fff' }}>
            <h3 style={{ marginTop: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
              <Shield size={20} color="#14b8a6" />
              Platform Highlights
            </h3>
            <ul style={{ paddingLeft: 18, margin: '12px 0', display: 'grid', gap: 10, fontSize: '0.93rem' }}>
              <li>4 Full Insurance Lines: Health, Life, Vehicle &amp; Property</li>
              <li>Side-by-side policy comparison &amp; eligibility rules</li>
              <li>Transparent illustrative premium breakdown</li>
              <li>Cash-free simulated gateway with instant receipts</li>
              <li>Local Scikit-learn / NumPy advisory risk &amp; fraud alerts</li>
            </ul>
          </div>
        </div>
      </section>

      <section className="container" style={{ padding: '44px 20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20, flexWrap: 'wrap', gap: 12 }}>
          <div>
            <h2 style={{ margin: 0, color: 'var(--navy-900)' }}>Insurance Categories</h2>
            <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
              Choose a category to inspect eligibility rules, coverage details, and active products.
            </p>
          </div>
          <Link to="/categories" className="btn btn-outline btn-sm">
            View All Details
          </Link>
        </div>

        <div className="grid-4">
          {CATEGORIES.map((cat) => {
            const Icon = cat.icon;
            return (
              <Link key={cat.code} to={`/policies?category=${cat.code}`} className="card" style={{ display: 'block' }}>
                <div
                  style={{
                    width: 44,
                    height: 44,
                    borderRadius: 10,
                    background: 'var(--teal-50)',
                    color: 'var(--teal-600)',
                    display: 'grid',
                    placeItems: 'center',
                    marginBottom: 14,
                  }}
                >
                  <Icon size={22} />
                </div>
                <h3 style={{ margin: '0 0 8px', color: 'var(--navy-900)' }}>{cat.title}</h3>
                <p style={{ margin: 0, color: 'var(--slate-600)', fontSize: '0.9rem' }}>{cat.desc}</p>
              </Link>
            );
          })}
        </div>
      </section>

      <section className="container" style={{ padding: '0 20px 44px' }}>
        <div className="grid-2">
          <div className="card">
            <h3 style={{ marginTop: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Activity size={20} color="var(--teal-600)" />
              Local AI/ML Risk Assessment
            </h3>
            <p style={{ color: 'var(--slate-600)', marginBottom: 0 }}>
              Evaluates applicant age, insurance category, sum insured, tenure, and declared risk factors locally
              to output an illustrative 0–100 risk score with transparent contributing factors.
            </p>
          </div>
          <div className="card">
            <h3 style={{ marginTop: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <ShieldAlert size={20} color="var(--teal-600)" />
              Explainable Advisory Fraud Detection
            </h3>
            <p style={{ color: 'var(--slate-600)', marginBottom: 0 }}>
              Detects unusual claim ratios, early inception claims, high claim frequency, duplicate patterns, and
              policy-claim inconsistencies. Strictly advisory — human administrators make all final decisions.
            </p>
          </div>
        </div>
      </section>

      <section className="container" style={{ padding: '0 20px 56px' }}>
        <RatingWidget allowSubmit={false} />
      </section>
    </PublicLayout>
  );
}
