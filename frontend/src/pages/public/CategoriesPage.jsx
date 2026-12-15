import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PublicLayout } from '../../components/Layout';
import { formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function CategoriesPage() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/insurance/categories/')
      .then((res) => setCategories(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '36px 20px' }}>
        <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Insurance Categories</h1>
        <p style={{ color: 'var(--slate-600)', marginBottom: 24 }}>
          Explore coverage scope, eligibility criteria, and claim documentation requirements across all four lines.
        </p>

        {loading ? (
          <div className="card">Loading categories...</div>
        ) : categories.length === 0 ? (
          <div className="empty-state">No active insurance categories found.</div>
        ) : (
          <div className="grid-2">
            {categories.map((cat) => (
              <div key={cat.id} className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span className="badge badge-teal">{cat.code}</span>
                  <span style={{ fontSize: '0.85rem', color: 'var(--slate-600)' }}>
                    {cat.product_count} active product(s)
                  </span>
                </div>
                <h2 style={{ margin: '10px 0 8px', color: 'var(--navy-900)' }}>{cat.name}</h2>
                {(cat.min_base_rate_percent != null || cat.max_coverage_limit != null) && (
                  <div style={{ display: 'flex', gap: 14, flexWrap: 'wrap', fontSize: '0.82rem', color: 'var(--teal-600)', fontWeight: 700, marginBottom: 8 }}>
                    {cat.min_base_rate_percent != null && <span>From {cat.min_base_rate_percent}% base rate</span>}
                    {cat.max_coverage_limit != null && <span>Up to {formatCurrency(cat.max_coverage_limit)} cover</span>}
                  </div>
                )}
                <p style={{ color: 'var(--slate-700)' }}>{cat.description}</p>
                <div style={{ background: 'var(--slate-50)', padding: 12, borderRadius: 8, marginBottom: 12 }}>
                  <strong style={{ fontSize: '0.84rem', color: 'var(--navy-900)' }}>Eligibility Rules:</strong>
                  <p style={{ margin: '4px 0 0', fontSize: '0.88rem', color: 'var(--slate-600)' }}>
                    {cat.eligibility_summary}
                  </p>
                </div>
                <div style={{ background: 'var(--slate-50)', padding: 12, borderRadius: 8, marginBottom: 16 }}>
                  <strong style={{ fontSize: '0.84rem', color: 'var(--navy-900)' }}>Claim Requirements:</strong>
                  <p style={{ margin: '4px 0 0', fontSize: '0.88rem', color: 'var(--slate-600)' }}>
                    {cat.claim_requirements_summary}
                  </p>
                </div>
                <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                  <Link to={`/policies?category=${cat.code}`} className="btn btn-primary btn-sm">
                    Browse {cat.name} Plans
                  </Link>
                  <Link to={`/calculator?category=${cat.code}`} className="btn btn-outline btn-sm">
                    Quick Quote Calculator
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </PublicLayout>
  );
}
