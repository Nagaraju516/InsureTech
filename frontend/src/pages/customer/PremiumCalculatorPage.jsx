import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Calculator } from 'lucide-react';
import { PortalLayout, PublicLayout } from '../../components/Layout';
import { formatCurrency } from '../../components/Charts';
import { useAuth } from '../../context/AuthContext';
import api, { extractApiError } from '../../services/api';

export default function PremiumCalculatorPage() {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [history, setHistory] = useState([]);
  const [tierComparison, setTierComparison] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const [form, setForm] = useState({
    category_code: searchParams.get('category') || 'HEALTH',
    product_id: searchParams.get('product') || '',
    coverage_amount: 500000,
    duration_years: 1,
    customer_age: 32,
    coverage_tier: 'STANDARD',
    family_members_count: 1,
    pre_existing_conditions: false,
    smoker: false,
    occupation_risk: 'LOW',
    critical_illness_rider: false,
    vehicle_type: 'CAR',
    vehicle_age_years: 2,
    coverage_type: 'COMPREHENSIVE',
    no_claim_bonus_years: 1,
    property_type: 'APARTMENT',
    property_value: 2500000,
    building_age_years: 5,
    fire_protection: true,
    natural_disaster_zone: false,
  });

  const loadHistory = () => {
    if (user?.role === 'CUSTOMER') {
      api
        .get('/premiums/history/')
        .then((res) => setHistory(res.data?.results || res.data || []))
        .catch(() => {});
    }
  };

  useEffect(() => {
    api
      .get('/insurance/products/')
      .then((res) => setProducts(res.data?.results || res.data || []))
      .catch(() => {});
    loadHistory();
  }, [user]);

  const filteredProducts = products.filter((p) => p.category_code === form.category_code);

  const handleCalculate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const payload = {
        ...form,
        product_id: form.product_id ? Number(form.product_id) : null,
        coverage_amount: Number(form.coverage_amount),
        duration_years: Number(form.duration_years),
        customer_age: Number(form.customer_age),
        family_members_count: Number(form.family_members_count),
        vehicle_age_years: Number(form.vehicle_age_years),
        no_claim_bonus_years: Number(form.no_claim_bonus_years),
        property_value: form.property_value ? Number(form.property_value) : null,
        building_age_years: Number(form.building_age_years),
      };
      const [res, cmpRes] = await Promise.all([
        api.post('/premiums/calculate/', payload),
        api.post('/premiums/compare-tiers/', payload),
      ]);
      setResult(res.data);
      setTierComparison(cmpRes.data?.tiers || []);
      loadHistory();
    } catch (err) {
      setError(extractApiError(err, 'Premium calculation failed.'));
    } finally {
      setLoading(false);
    }
  };

  const Wrapper = user && user.role === 'CUSTOMER' ? PortalLayout : PublicLayout;
  const wrapperProps = user && user.role === 'CUSTOMER' ? { role: 'CUSTOMER' } : {};

  return (
    <Wrapper {...wrapperProps}>
      <div className={user?.role === 'CUSTOMER' ? '' : 'container'} style={user?.role === 'CUSTOMER' ? {} : { padding: '36px 20px' }}>
        <h1 style={{ marginTop: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 10 }}>
          <Calculator size={26} color="var(--teal-600)" />
          Category-Specific Premium Calculator
        </h1>
        <p style={{ color: 'var(--slate-600)' }}>
          Compute transparent illustrative premiums across Health, Life, Vehicle, and Property lines.
        </p>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
          {[
            { label: 'Sample Health Quote', category_code: 'HEALTH', coverage_amount: 500000, duration_years: 2, customer_age: 35, family_members_count: 2 },
            { label: 'Sample Life Quote', category_code: 'LIFE', coverage_amount: 2000000, duration_years: 15, customer_age: 32 },
            { label: 'Sample Vehicle Quote', category_code: 'VEHICLE', coverage_amount: 800000, duration_years: 1, customer_age: 29, vehicle_age_years: 2 },
            { label: 'Sample Property Quote', category_code: 'PROPERTY', coverage_amount: 3500000, duration_years: 5, customer_age: 40, property_value: 5000000 },
          ].map((preset) => (
            <button
              key={preset.category_code}
              type="button"
              className="btn btn-outline btn-sm"
              onClick={() => {
                const { label, ...fields } = preset;
                setForm((prev) => ({ ...prev, ...fields, product_id: '' }));
                setError('');
              }}
            >
              {preset.label}
            </button>
          ))}
        </div>

        <div className="grid-2" style={{ alignItems: 'start' }}>
          <div className="card">
            {error && <div className="alert alert-error">{error}</div>}
            <form onSubmit={handleCalculate}>
              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label" htmlFor="calc-cat">Insurance Category</label>
                  <select
                    id="calc-cat"
                    className="form-control"
                    value={form.category_code}
                    onChange={(e) => setForm({ ...form, category_code: e.target.value, product_id: '' })}
                  >
                    <option value="HEALTH">Health Insurance</option>
                    <option value="LIFE">Life Insurance</option>
                    <option value="VEHICLE">Vehicle Insurance</option>
                    <option value="PROPERTY">Property Insurance</option>
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label" htmlFor="calc-prod">Plan (Optional)</label>
                  <select
                    id="calc-prod"
                    className="form-control"
                    value={form.product_id}
                    onChange={(e) => setForm({ ...form, product_id: e.target.value })}
                  >
                    <option value="">Category Baseline Formula</option>
                    {filteredProducts.map((p) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid-3">
                <div className="form-group">
                  <label className="form-label" htmlFor="calc-cov">Coverage Amount (₹)</label>
                  <input id="calc-cov" type="number" min="1000" className="form-control" required value={form.coverage_amount} onChange={(e) => setForm({ ...form, coverage_amount: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label" htmlFor="calc-dur">Duration (Years)</label>
                  <input id="calc-dur" type="number" min="1" max="40" className="form-control" required value={form.duration_years} onChange={(e) => setForm({ ...form, duration_years: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label" htmlFor="calc-age">Customer Age</label>
                  <input id="calc-age" type="number" min="18" max="95" className="form-control" required value={form.customer_age} onChange={(e) => setForm({ ...form, customer_age: e.target.value })} />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="calc-tier">Coverage Tier</label>
                <select id="calc-tier" className="form-control" value={form.coverage_tier} onChange={(e) => setForm({ ...form, coverage_tier: e.target.value })}>
                  <option value="BASIC">Basic (0.90x)</option>
                  <option value="STANDARD">Standard (1.00x)</option>
                  <option value="COMPREHENSIVE">Comprehensive (1.22x)</option>
                </select>
              </div>

              {form.category_code === 'HEALTH' && (
                <div style={{ background: 'var(--slate-50)', padding: 14, borderRadius: 8, marginBottom: 16 }}>
                  <div className="form-group">
                    <label className="form-label" htmlFor="calc-fam">Family Members Covered</label>
                    <input id="calc-fam" type="number" min="1" max="10" className="form-control" value={form.family_members_count} onChange={(e) => setForm({ ...form, family_members_count: e.target.value })} />
                  </div>
                  <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
                    <label><input type="checkbox" checked={form.pre_existing_conditions} onChange={(e) => setForm({ ...form, pre_existing_conditions: e.target.checked })} /> Pre-existing condition</label>
                    <label><input type="checkbox" checked={form.smoker} onChange={(e) => setForm({ ...form, smoker: e.target.checked })} /> Smoker</label>
                  </div>
                </div>
              )}

              {form.category_code === 'LIFE' && (
                <div style={{ background: 'var(--slate-50)', padding: 14, borderRadius: 8, marginBottom: 16 }}>
                  <div className="form-group">
                    <label className="form-label" htmlFor="calc-occ">Occupation Risk Level</label>
                    <select id="calc-occ" className="form-control" value={form.occupation_risk} onChange={(e) => setForm({ ...form, occupation_risk: e.target.value })}>
                      <option value="LOW">Low</option>
                      <option value="MEDIUM">Medium</option>
                      <option value="HIGH">High</option>
                    </select>
                  </div>
                  <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
                    <label><input type="checkbox" checked={form.smoker} onChange={(e) => setForm({ ...form, smoker: e.target.checked })} /> Smoker</label>
                    <label><input type="checkbox" checked={form.critical_illness_rider} onChange={(e) => setForm({ ...form, critical_illness_rider: e.target.checked })} /> Critical Illness Rider</label>
                  </div>
                </div>
              )}

              {form.category_code === 'VEHICLE' && (
                <div style={{ background: 'var(--slate-50)', padding: 14, borderRadius: 8, marginBottom: 16 }}>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-vt">Vehicle Type</label>
                      <select id="calc-vt" className="form-control" value={form.vehicle_type} onChange={(e) => setForm({ ...form, vehicle_type: e.target.value })}>
                        <option value="CAR">Car</option>
                        <option value="TWO_WHEELER">Two-Wheeler</option>
                        <option value="COMMERCIAL">Commercial</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-vcov">Coverage Type</label>
                      <select id="calc-vcov" className="form-control" value={form.coverage_type} onChange={(e) => setForm({ ...form, coverage_type: e.target.value })}>
                        <option value="COMPREHENSIVE">Comprehensive</option>
                        <option value="THIRD_PARTY">Third-Party Only</option>
                      </select>
                    </div>
                  </div>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-vage">Vehicle Age (yrs)</label>
                      <input id="calc-vage" type="number" min="0" max="30" className="form-control" value={form.vehicle_age_years} onChange={(e) => setForm({ ...form, vehicle_age_years: e.target.value })} />
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-ncb">No-Claim Bonus (yrs)</label>
                      <input id="calc-ncb" type="number" min="0" max="10" className="form-control" value={form.no_claim_bonus_years} onChange={(e) => setForm({ ...form, no_claim_bonus_years: e.target.value })} />
                    </div>
                  </div>
                </div>
              )}

              {form.category_code === 'PROPERTY' && (
                <div style={{ background: 'var(--slate-50)', padding: 14, borderRadius: 8, marginBottom: 16 }}>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-pt">Property Type</label>
                      <select id="calc-pt" className="form-control" value={form.property_type} onChange={(e) => setForm({ ...form, property_type: e.target.value })}>
                        <option value="APARTMENT">Apartment</option>
                        <option value="INDEPENDENT_HOUSE">Independent House</option>
                        <option value="COMMERCIAL">Commercial</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="calc-bage">Building Age (yrs)</label>
                      <input id="calc-bage" type="number" min="0" max="100" className="form-control" value={form.building_age_years} onChange={(e) => setForm({ ...form, building_age_years: e.target.value })} />
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
                    <label><input type="checkbox" checked={form.fire_protection} onChange={(e) => setForm({ ...form, fire_protection: e.target.checked })} /> Certified Fire Protection</label>
                    <label><input type="checkbox" checked={form.natural_disaster_zone} onChange={(e) => setForm({ ...form, natural_disaster_zone: e.target.checked })} /> Natural Disaster Zone</label>
                  </div>
                </div>
              )}

              <button type="submit" className="btn btn-teal" disabled={loading}>
                {loading ? 'Calculating...' : 'Calculate Illustrative Premium'}
              </button>
            </form>
          </div>

          <div className="card">
            <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Calculation Breakdown</h2>
            {!result ? (
              <div className="empty-state">
                Fill in the category inputs and click <strong>Calculate Illustrative Premium</strong> to view the itemized breakdown.
              </div>
            ) : (
              <div>
                <div style={{ background: 'var(--navy-900)', color: '#fff', padding: 18, borderRadius: 12, marginBottom: 16 }}>
                  <div style={{ fontSize: '0.84rem', opacity: 0.85 }}>Final Illustrative Premium</div>
                  <div style={{ fontSize: '2rem', fontWeight: 800 }}>{formatCurrency(result.final_premium)}</div>
                  <div style={{ fontSize: '0.82rem', color: '#5eead4' }}>
                    {result.category_code} · {result.breakdown?.duration_years} year(s) · {result.breakdown?.coverage_tier}
                  </div>
                </div>

                <div style={{ display: 'grid', gap: 10, fontSize: '0.93rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span>Base Premium ({result.breakdown?.base_rate_percent}% rate)</span>
                    <strong>{formatCurrency(result.base_premium)}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--warning)' }}>
                    <span>Applicable Risk Loadings</span>
                    <strong>+ {formatCurrency(result.loading_amount)}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--success)' }}>
                    <span>Applicable Discounts</span>
                    <strong>- {formatCurrency(result.discount_amount)}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span>Sample Tax ({result.tax_rate_percent}%)</span>
                    <strong>+ {formatCurrency(result.tax_amount)}</strong>
                  </div>
                </div>

                {(result.breakdown?.loading_items || []).length > 0 && (
                  <div style={{ marginTop: 14 }}>
                    <strong style={{ fontSize: '0.84rem' }}>Loading Details:</strong>
                    <ul style={{ margin: '4px 0', paddingLeft: 18, fontSize: '0.85rem' }}>
                      {result.breakdown.loading_items.map((item, idx) => (
                        <li key={idx}>{item.label}: {formatCurrency(item.amount)}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {(result.breakdown?.discount_items || []).length > 0 && (
                  <div style={{ marginTop: 10 }}>
                    <strong style={{ fontSize: '0.84rem' }}>Discount Details:</strong>
                    <ul style={{ margin: '4px 0', paddingLeft: 18, fontSize: '0.85rem' }}>
                      {result.breakdown.discount_items.map((item, idx) => (
                        <li key={idx}>{item.label}: {formatCurrency(item.amount)}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="alert alert-info" style={{ marginTop: 16, marginBottom: 0, fontSize: '0.82rem' }}>
                  {result.breakdown?.disclaimer}
                </div>

                {tierComparison.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <strong style={{ fontSize: '0.85rem', color: 'var(--navy-900)' }}>3-Tier Quote Comparison:</strong>
                    <div className="grid-3" style={{ marginTop: 8, gap: 8 }}>
                      {tierComparison.map((t) => (
                        <div key={t.tier} style={{ background: 'var(--slate-50)', padding: 10, borderRadius: 8, fontSize: '0.82rem' }}>
                          <div style={{ fontWeight: 700, color: 'var(--teal-600)' }}>{t.tier}</div>
                          <div style={{ fontWeight: 800, color: 'var(--navy-900)', marginTop: 4 }}>{formatCurrency(t.final_premium)}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {user?.role === 'CUSTOMER' && history.length > 0 && (
          <div className="card" style={{ marginTop: 22 }}>
            <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Saved Illustrative Quote History</h3>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Category</th>
                    <th>Base Premium</th>
                    <th>Loadings</th>
                    <th>Discounts</th>
                    <th>Sample Tax</th>
                    <th>Final Premium</th>
                    <th>Calculated On</th>
                  </tr>
                </thead>
                <tbody>
                  {history.slice(0, 8).map((item) => (
                    <tr key={item.id}>
                      <td><span className="badge badge-teal">{item.category_code}</span></td>
                      <td>{formatCurrency(item.base_premium)}</td>
                      <td>{formatCurrency(item.loading_amount)}</td>
                      <td>{formatCurrency(item.discount_amount)}</td>
                      <td>{formatCurrency(item.tax_amount)}</td>
                      <td><strong>{formatCurrency(item.final_premium)}</strong></td>
                      <td style={{ fontSize: '0.82rem' }}>{new Date(item.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </Wrapper>
  );
}
