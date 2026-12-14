import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminProductsPage() {
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [error, setError] = useState('');
  const [msg, setMsg] = useState('');

  const [form, setForm] = useState({
    category: '',
    product_code: '',
    name: '',
    sub_type: '',
    summary: '',
    coverage_text: 'In-patient hospitalization\nPre & post care',
    exclusions_text: 'Cosmetic procedures\nIntentional damage',
    min_coverage_amount: '100000',
    max_coverage_amount: '2500000',
    base_rate_percent: '1.50',
    min_duration_years: 1,
    max_duration_years: 10,
  });

  const loadData = () => {
    setLoading(true);
    Promise.all([
      api.get('/insurance/categories/'),
      api.get('/insurance/products/?include_inactive=true'),
    ])
      .then(([catRes, prodRes]) => {
        const cats = catRes.data || [];
        setCategories(cats);
        if (!form.category && cats.length > 0) {
          setForm((prev) => ({ ...prev, category: String(cats[0].id) }));
        }
        setProducts(prodRes.data?.results || prodRes.data || []);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      await api.post('/insurance/products/', {
        category: Number(form.category),
        product_code: form.product_code.trim(),
        name: form.name.trim(),
        sub_type: form.sub_type.trim(),
        summary: form.summary.trim(),
        coverage_details: form.coverage_text.split('\n').map((s) => s.trim()).filter(Boolean),
        exclusions: form.exclusions_text.split('\n').map((s) => s.trim()).filter(Boolean),
        eligibility_rules: { min_age: 18, max_age: 75 },
        min_coverage_amount: form.min_coverage_amount,
        max_coverage_amount: form.max_coverage_amount,
        base_rate_percent: form.base_rate_percent,
        min_duration_years: Number(form.min_duration_years),
        max_duration_years: Number(form.max_duration_years),
        is_active: true,
      });
      setMsg('Insurance product created successfully.');
      setShowForm(false);
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const toggleProduct = async (id) => {
    await api.post(`/insurance/products/${id}/toggle-active/`);
    loadData();
  };

  const handleEditSave = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      await api.patch(`/insurance/products/${editingProduct.id}/`, {
        name: editingProduct.name,
        sub_type: editingProduct.sub_type,
        summary: editingProduct.summary,
        min_coverage_amount: editingProduct.min_coverage_amount,
        max_coverage_amount: editingProduct.max_coverage_amount,
        base_rate_percent: editingProduct.base_rate_percent,
      });
      setEditingProduct(null);
      setMsg('Insurance product updated successfully.');
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Insurance Product Management</h1>
        <button type="button" className="btn btn-teal btn-sm" onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : '+ Add Insurance Product'}
        </button>
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {showForm && (
        <div className="card" style={{ marginBottom: 20 }}>
          <h3 style={{ marginTop: 0 }}>Create New Insurance Product</h3>
          <form onSubmit={handleCreate}>
            <div className="grid-3">
              <div className="form-group">
                <label className="form-label">Category</label>
                <select className="form-control" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>{c.name}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Product Code *</label>
                <input className="form-control" required placeholder="e.g. HLTH-PRO-03" value={form.product_code} onChange={(e) => setForm({ ...form, product_code: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Sub-Type *</label>
                <input className="form-control" required placeholder="e.g. Senior Health" value={form.sub_type} onChange={(e) => setForm({ ...form, sub_type: e.target.value })} />
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Product Name *</label>
              <input className="form-control" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Summary *</label>
              <textarea className="form-control" rows={2} required value={form.summary} onChange={(e) => setForm({ ...form, summary: e.target.value })} />
            </div>
            <div className="grid-3">
              <div className="form-group">
                <label className="form-label">Min Coverage (₹)</label>
                <input type="number" className="form-control" required value={form.min_coverage_amount} onChange={(e) => setForm({ ...form, min_coverage_amount: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Max Coverage (₹)</label>
                <input type="number" className="form-control" required value={form.max_coverage_amount} onChange={(e) => setForm({ ...form, max_coverage_amount: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Base Rate (%)</label>
                <input type="number" step="0.01" className="form-control" required value={form.base_rate_percent} onChange={(e) => setForm({ ...form, base_rate_percent: e.target.value })} />
              </div>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Coverage Items (one per line)</label>
                <textarea className="form-control" rows={3} value={form.coverage_text} onChange={(e) => setForm({ ...form, coverage_text: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Exclusions (one per line)</label>
                <textarea className="form-control" rows={3} value={form.exclusions_text} onChange={(e) => setForm({ ...form, exclusions_text: e.target.value })} />
              </div>
            </div>
            <button type="submit" className="btn btn-primary">Save Product</button>
          </form>
        </div>
      )}

      {loading ? (
        <div className="card">Loading products...</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Code</th>
                <th>Product Name</th>
                <th>Category</th>
                <th>Coverage Bounds</th>
                <th>Base Rate</th>
                <th>Status</th>
                <th>Toggle</th>
              </tr>
            </thead>
            <tbody>
              {products.map((p) => (
                <tr key={p.id}>
                  <td><strong>{p.product_code}</strong></td>
                  <td>
                    <div>{p.name}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>{p.sub_type}</div>
                  </td>
                  <td><span className="badge badge-teal">{p.category_code}</span></td>
                  <td style={{ fontSize: '0.84rem' }}>
                    {formatCurrency(p.min_coverage_amount)} – {formatCurrency(p.max_coverage_amount)}
                  </td>
                  <td>{p.base_rate_percent}%</td>
                  <td><StatusBadge status={p.is_active ? 'ACTIVE' : 'CANCELLED'} /></td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => setEditingProduct({ ...p })}>
                        Edit
                      </button>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => toggleProduct(p.id)}>
                        {p.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {editingProduct && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Edit Product">
          <div className="modal-panel">
            <h2 style={{ marginTop: 0 }}>Edit Product ({editingProduct.product_code})</h2>
            <form onSubmit={handleEditSave}>
              <div className="form-group">
                <label className="form-label">Product Name</label>
                <input className="form-control" required value={editingProduct.name} onChange={(e) => setEditingProduct({ ...editingProduct, name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Sub-Type</label>
                <input className="form-control" required value={editingProduct.sub_type} onChange={(e) => setEditingProduct({ ...editingProduct, sub_type: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Summary</label>
                <textarea className="form-control" rows={2} required value={editingProduct.summary} onChange={(e) => setEditingProduct({ ...editingProduct, summary: e.target.value })} />
              </div>
              <div className="grid-3">
                <div className="form-group">
                  <label className="form-label">Min Coverage</label>
                  <input type="number" className="form-control" required value={editingProduct.min_coverage_amount} onChange={(e) => setEditingProduct({ ...editingProduct, min_coverage_amount: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label">Max Coverage</label>
                  <input type="number" className="form-control" required value={editingProduct.max_coverage_amount} onChange={(e) => setEditingProduct({ ...editingProduct, max_coverage_amount: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label">Base Rate (%)</label>
                  <input type="number" step="0.01" className="form-control" required value={editingProduct.base_rate_percent} onChange={(e) => setEditingProduct({ ...editingProduct, base_rate_percent: e.target.value })} />
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                <button type="button" className="btn btn-outline" onClick={() => setEditingProduct(null)}>Cancel</button>
                <button type="submit" className="btn btn-teal">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
