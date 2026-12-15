import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowLeftRight, Search, X } from 'lucide-react';
import { PublicLayout } from '../../components/Layout';
import { formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function PolicyListingPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState(searchParams.get('category') || '');
  const [compareIds, setCompareIds] = useState([]);
  const [compareData, setCompareData] = useState(null);
  const [compareError, setCompareError] = useState('');

  const loadProducts = (catVal, searchVal) => {
    setLoading(true);
    const params = new URLSearchParams();
    if (catVal) params.set('category', catVal);
    if (searchVal) params.set('search', searchVal);
    api
      .get(`/insurance/products/?${params.toString()}`)
      .then((res) => setProducts(res.data?.results || res.data || []))
      .catch(() => setProducts([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadProducts(category, search);
  }, [category]);

  const handleCategoryChange = (val) => {
    setCategory(val);
    if (val) setSearchParams({ category: val });
    else setSearchParams({});
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    loadProducts(category, search);
  };

  const toggleCompare = (id) => {
    setCompareError('');
    setCompareIds((prev) => {
      if (prev.includes(id)) return prev.filter((item) => item !== id);
      if (prev.length >= 4) {
        setCompareError('You can compare up to 4 products at a time.');
        return prev;
      }
      return [...prev, id];
    });
  };

  const runCompare = async () => {
    if (compareIds.length < 2) {
      setCompareError('Select at least 2 products to compare side by side.');
      return;
    }
    try {
      const res = await api.get(`/insurance/products/compare/?ids=${compareIds.join(',')}`);
      setCompareData(res.data.products || []);
    } catch {
      setCompareError('Unable to load product comparison.');
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '36px 20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: 16, marginBottom: 20 }}>
          <div>
            <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Insurance Policy Catalog</h1>
            <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
              Filter by category, search benefits, or compare up to 4 plans side by side.
            </p>
          </div>
          {compareIds.length > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span className="badge badge-teal">{compareIds.length} selected</span>
              <button type="button" className="btn btn-teal btn-sm" onClick={runCompare}>
                <ArrowLeftRight size={15} />
                Compare Selected
              </button>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => setCompareIds([])}>
                Clear
              </button>
            </div>
          )}
        </div>

        {compareError && <div className="alert alert-error">{compareError}</div>}

        <div className="card" style={{ marginBottom: 22 }}>
          <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center' }}>
            <div style={{ flex: '1 1 260px', position: 'relative' }}>
              <input
                type="text"
                className="form-control"
                placeholder="Search by plan name, code, or coverage..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <select
              aria-label="Filter by insurance category"
              className="form-control"
              style={{ width: 200 }}
              value={category}
              onChange={(e) => handleCategoryChange(e.target.value)}
            >
              <option value="">All Categories</option>
              <option value="HEALTH">Health Insurance</option>
              <option value="LIFE">Life Insurance</option>
              <option value="VEHICLE">Vehicle Insurance</option>
              <option value="PROPERTY">Property Insurance</option>
            </select>
            <button type="submit" className="btn btn-primary">
              <Search size={16} />
              Search
            </button>
            {(search || category) && (
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => {
                  setSearch('');
                  handleCategoryChange('');
                  loadProducts('', '');
                }}
              >
                <X size={16} />
                Reset Filters
              </button>
            )}
            <span style={{ fontSize: '0.84rem', color: 'var(--slate-600)', marginLeft: 'auto' }}>
              {products.length} plan(s) shown
            </span>
          </form>
        </div>

        {loading ? (
          <div className="card">Loading insurance products...</div>
        ) : products.length === 0 ? (
          <div className="empty-state">No insurance products match your filter criteria.</div>
        ) : (
          <div className="grid-2">
            {products.map((prod) => {
              const selected = compareIds.includes(prod.id);
              return (
                <div key={prod.id} className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                      <span className="badge badge-teal">{prod.category_code}</span>
                      <span style={{ fontSize: '0.82rem', color: 'var(--slate-600)' }}>{prod.product_code}</span>
                    </div>
                    <h2 style={{ margin: '0 0 6px', fontSize: '1.2rem', color: 'var(--navy-900)' }}>{prod.name}</h2>
                    <div style={{ fontSize: '0.85rem', color: 'var(--teal-600)', fontWeight: 600, marginBottom: 8 }}>
                      {prod.sub_type}
                    </div>
                    <p style={{ color: 'var(--slate-600)', fontSize: '0.92rem' }}>{prod.summary}</p>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, background: 'var(--slate-50)', padding: 12, borderRadius: 8, marginBottom: 14 }}>
                      <div>
                        <div style={{ fontSize: '0.76rem', color: 'var(--slate-600)' }}>Coverage Range</div>
                        <strong style={{ fontSize: '0.86rem' }}>
                          {formatCurrency(prod.min_coverage_amount)} – {formatCurrency(prod.max_coverage_amount)}
                        </strong>
                      </div>
                      <div>
                        <div style={{ fontSize: '0.76rem', color: 'var(--slate-600)' }}>Illustrative Base Rate</div>
                        <strong style={{ fontSize: '0.86rem' }}>{prod.base_rate_percent}% / yr</strong>
                      </div>
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                    <Link to={`/policies/${prod.id}`} className="btn btn-primary btn-sm">
                      View Details &amp; Purchase
                    </Link>
                    <button
                      type="button"
                      className={`btn btn-sm ${selected ? 'btn-teal' : 'btn-outline'}`}
                      onClick={() => toggleCompare(prod.id)}
                    >
                      {selected ? 'Selected for Compare' : 'Compare'}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {compareData && (
          <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Policy Comparison">
            <div className="modal-panel" style={{ maxWidth: 920 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                <h2 style={{ margin: 0, color: 'var(--navy-900)' }}>Side-by-Side Policy Comparison</h2>
                <button type="button" className="btn btn-outline btn-sm" onClick={() => setCompareData(null)}>
                  <X size={15} /> Close
                </button>
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Attribute</th>
                      {compareData.map((p) => (
                        <th key={p.id}>{p.name}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td><strong>Category / Sub-type</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>{p.category_code} · {p.sub_type}</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Coverage Bounds</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>{formatCurrency(p.min_coverage_amount)} – {formatCurrency(p.max_coverage_amount)}</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Duration</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>{p.min_duration_years} – {p.max_duration_years} yrs</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Base Rate</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>{p.base_rate_percent}%</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Key Coverage</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>
                          <ul style={{ margin: 0, paddingLeft: 16 }}>
                            {(p.coverage_details || []).map((c, idx) => (
                              <li key={idx}>{c}</li>
                            ))}
                          </ul>
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Exclusions</strong></td>
                      {compareData.map((p) => (
                        <td key={p.id}>
                          <ul style={{ margin: 0, paddingLeft: 16 }}>
                            {(p.exclusions || []).map((ex, idx) => (
                              <li key={idx}>{ex}</li>
                            ))}
                          </ul>
                        </td>
                      ))}
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </PublicLayout>
  );
}
